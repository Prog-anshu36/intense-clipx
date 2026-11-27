"""Coordinate safe persistence and validation of a single uploaded video."""

from uuid import uuid4

from fastapi import UploadFile

from backend.api.schemas.upload_schema import UploadResponse
from backend.config import Settings
from backend.core.exceptions import IntensityClipperError, UploadValidationError
from backend.ingestion.file_validator import FileValidator
from backend.ingestion.metadata_extractor import MetadataExtractor
from backend.ingestion.upload_handler import UploadHandler
from backend.ingestion.video_probe import VideoProbe
from backend.storage.file_manager import FileManager
from backend.storage.path_manager import PathManager


class IngestionService:
    def __init__(self, settings: Settings) -> None:
        self.paths = PathManager(settings.storage_root)
        self.files = FileManager()
        validator = FileValidator(settings.max_upload_size_mb)
        self.validator = validator
        self.upload_handler = UploadHandler(validator, settings.upload_chunk_size_bytes)
        self.probe = VideoProbe(settings.ffprobe_path)
        self.metadata_extractor = MetadataExtractor()

    async def ingest(self, upload: UploadFile) -> UploadResponse:
        filename = self.validator.validate_filename(upload.filename)
        job_id = str(uuid4())
        suffix = upload.filename and upload.filename[upload.filename.rfind(".") :] or ""
        temporary_path = self.paths.temporary_upload_path(job_id)
        final_path = self.paths.upload_path(job_id, suffix)
        try:
            size_bytes = await self.upload_handler.save_to_temporary_path(upload, temporary_path)
            metadata = self.metadata_extractor.extract(self.probe.probe(temporary_path))
            if not metadata.has_audio:
                raise UploadValidationError("The uploaded video must contain an audio stream.")
            self.files.move(temporary_path, final_path)
        except IntensityClipperError:
            self.files.remove_if_exists(temporary_path)
            raise
        return UploadResponse(
            job_id=job_id,
            original_filename=filename,
            stored_filename=final_path.name,
            size_bytes=size_bytes,
            metadata=metadata,
        )
