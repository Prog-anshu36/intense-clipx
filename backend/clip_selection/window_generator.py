"""Create a fixed-duration window that contains a scored candidate."""

from dataclasses import dataclass

from backend.viral_detection.candidate_generator import CandidateMoment


@dataclass(frozen=True)
class ClipWindow:
    candidate_id: str
    start_seconds: float
    end_seconds: float
    candidate_score: float


class WindowGenerator:
    def __init__(self, duration_seconds: float = 50.0, hook_lead_seconds: float = 3.0) -> None:
        self.duration_seconds = duration_seconds
        self.hook_lead_seconds = hook_lead_seconds

    def generate(self, candidate: CandidateMoment, source_duration: float) -> ClipWindow | None:
        if source_duration < self.duration_seconds or candidate.end_seconds - candidate.start_seconds > self.duration_seconds:
            return None
        # Preserve the entire candidate first; add a hook lead only when it fits.
        start = max(
            0.0,
            candidate.start_seconds - self.hook_lead_seconds,
            candidate.end_seconds - self.duration_seconds,
        )
        start = min(start, source_duration - self.duration_seconds)
        end = start + self.duration_seconds
        if not (start <= candidate.start_seconds and candidate.end_seconds <= end):
            return None
        return ClipWindow(candidate.candidate_id, start, end, candidate.score)
