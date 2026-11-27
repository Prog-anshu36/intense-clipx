"""Value objects for basic video analysis results."""

from dataclasses import dataclass


@dataclass(frozen=True)
class VideoAnalysis:
    width: int
    height: int
    frame_rate: float
    frame_count: int
    duration_seconds: float
