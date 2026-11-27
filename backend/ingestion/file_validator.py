"""Validate user supplied upload names and byte limits."""

from pathlib import Path

from backend.core.constants import SUPPORTED_VIDEO_EXTENSIONS
from backend.core.exceptions import UploadValidationError


class FileValidator:
    def __init__(self, max_upload_size_mb: int) -> None:
        self.max_bytes = max_upload_size_mb * 1024 * 1024

    def validate_filename(self, filename: str | None) -> str:
        if not filename:
            raise UploadValidationError("A video filename is required.")
        name = Path(filename).name
        if name != filename or name in {".", ".."}:
            raise UploadValidationError("Unsafe filename.")
        if Path(name).suffix.lower() not in SUPPORTED_VIDEO_EXTENSIONS:
            allowed = ", ".join(sorted(SUPPORTED_VIDEO_EXTENSIONS))
            raise UploadValidationError(f"Unsupported file type. Allowed: {allowed}.")
        return name

    def validate_size(self, size_bytes: int) -> None:
        if size_bytes <= 0:
            raise UploadValidationError("The uploaded video is empty.")
        if size_bytes > self.max_bytes:
            raise UploadValidationError(
                f"Upload exceeds the {self.max_bytes // (1024 * 1024)} MB limit."
            )
