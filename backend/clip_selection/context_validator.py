"""Reject windows without a validated, independently understandable candidate."""

from backend.clip_selection.window_generator import ClipWindow
from backend.viral_detection.candidate_generator import CandidateMoment


class ContextValidator:
    def is_valid(self, window: ClipWindow, candidate: CandidateMoment) -> bool:
        return (
            (candidate.standalone or candidate.score >= 70)
            and window.start_seconds <= candidate.start_seconds
            and candidate.end_seconds <= window.end_seconds
        )
