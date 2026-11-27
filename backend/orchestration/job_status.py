"""Validated orchestration stage and progress values."""

from dataclasses import dataclass

from backend.core.status import ProcessingStatus


@dataclass(frozen=True)
class JobStatus:
    status: ProcessingStatus
    stage: str
    progress: int
    error: str | None = None

    def __post_init__(self) -> None:
        if not 0 <= self.progress <= 100:
            raise ValueError("Job progress must be between 0 and 100.")
        if not self.stage.strip():
            raise ValueError("Job stage cannot be empty.")
