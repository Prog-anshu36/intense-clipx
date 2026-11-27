"""Job states shared by future orchestration and API layers."""

from enum import StrEnum


class ProcessingStatus(StrEnum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
