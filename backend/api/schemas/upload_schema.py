"""Schemas returned by the video ingestion API."""

from pydantic import BaseModel, Field


class VideoMetadata(BaseModel):
    duration_seconds: float = Field(gt=0)
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    frame_rate: float = Field(gt=0)
    video_codec: str
    audio_codec: str | None = None
    has_audio: bool
    format_name: str


class UploadResponse(BaseModel):
    job_id: str
    original_filename: str
    stored_filename: str
    size_bytes: int
    metadata: VideoMetadata
