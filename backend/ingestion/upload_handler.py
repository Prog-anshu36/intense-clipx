"""Stream uploads to disk without loading the entire video into memory."""

from pathlib import Path

from fastapi import UploadFile

from backend.core.constants import UPLOAD_CHUNK_SIZE_BYTES
from backend.core.exceptions import UploadValidationError
from backend.ingestion.file_validator import FileValidator


class UploadHandler:
    def __init__(self, validator: FileValidator, chunk_size: int = UPLOAD_CHUNK_SIZE_BYTES) -> None:
        self.validator = validator
        self.chunk_size = chunk_size

    async def save_to_temporary_path(self, upload: UploadFile, target: Path) -> int:
        size_bytes = 0
        try:
            with target.open("xb") as destination:
                while chunk := await upload.read(self.chunk_size):
                    size_bytes += len(chunk)
                    self.validator.validate_size(size_bytes)
                    destination.write(chunk)
        except UploadValidationError:
            target.unlink(missing_ok=True)
            raise
        finally:
            await upload.close()
        return size_bytes
