"""Approved clip API contracts."""

from pydantic import BaseModel


class ClipResponse(BaseModel):
    clip_id: str
    job_id: str
    start_seconds: float
    end_seconds: float
    viral_score: float
    quality_score: float
    status: str
    download_url: str
