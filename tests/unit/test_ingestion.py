import asyncio
from io import BytesIO

import pytest
from fastapi import UploadFile

from backend.config import Settings
from backend.core.exceptions import UploadValidationError
from backend.ingestion.file_validator import FileValidator
from backend.ingestion.ingestion_service import IngestionService


def test_validator_rejects_unsupported_extension():
    with pytest.raises(UploadValidationError, match="Unsupported"):
        FileValidator(max_upload_size_mb=1).validate_filename("clip.exe")


def test_validator_rejects_path_traversal():
    with pytest.raises(UploadValidationError, match="Unsafe"):
        FileValidator(max_upload_size_mb=1).validate_filename("../clip.mp4")


def test_ingestion_persists_only_verified_upload(tmp_path):
    settings = Settings(storage_root=tmp_path, ffprobe_path="unused")
    service = IngestionService(settings)
    service.probe.probe = lambda _: {
        "format": {"format_name": "mov,mp4,m4a,3gp,3g2,mj2", "duration": "1.0"},
        "streams": [
            {"codec_type": "video", "codec_name": "h264", "width": 1920, "height": 1080, "avg_frame_rate": "30/1"},
            {"codec_type": "audio", "codec_name": "aac"},
        ],
    }
    upload = UploadFile(filename="source.mp4", file=BytesIO(b"test-video-bytes"))

    result = asyncio.run(service.ingest(upload))

    assert result.metadata.has_audio is True
    assert result.metadata.frame_rate == 30
    assert (tmp_path / "input" / result.stored_filename).read_bytes() == b"test-video-bytes"
    assert not list((tmp_path / "temporary").glob("*"))


def test_ingestion_rejects_video_without_audio(tmp_path):
    service = IngestionService(Settings(storage_root=tmp_path, ffprobe_path="unused"))
    service.probe.probe = lambda _: {
        "format": {"format_name": "mp4", "duration": "1.0"},
        "streams": [
            {"codec_type": "video", "codec_name": "h264", "width": 1920, "height": 1080, "avg_frame_rate": "30/1"},
        ],
    }
    upload = UploadFile(filename="silent.mp4", file=BytesIO(b"video-only"))

    with pytest.raises(UploadValidationError, match="audio stream"):
        asyncio.run(service.ingest(upload))

    assert not list((tmp_path / "input").glob("*"))
    assert not list((tmp_path / "temporary").glob("*"))
