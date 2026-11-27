"""Processing job API contracts."""

from pydantic import BaseModel


class ProcessingStatusResponse(BaseModel):
    job_id: str
    status: str
    stage: str
    progress: int
    error: str | None = None
    elapsed_seconds: int = 0
    stage_elapsed_seconds: int = 0
    estimated_remaining_seconds: int | None = None
    approved_clip_count: int = 0
