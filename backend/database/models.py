"""Typed database records."""

from dataclasses import dataclass


@dataclass(frozen=True)
class JobRecord:
    job_id: str
    source_path: str
    status: str
    stage: str
    progress: int
    error: str | None
    created_at: str
    updated_at: str


@dataclass(frozen=True)
class ClipRecord:
    clip_id: str
    job_id: str
    path: str
    start_seconds: float
    end_seconds: float
    viral_score: float
    quality_score: float
    status: str
