"""Select non-overlapping, context-valid 50-second windows."""

from dataclasses import dataclass

from backend.clip_selection.boundary_optimizer import BoundaryOptimizer
from backend.clip_selection.candidate_ranker import CandidateRanker
from backend.clip_selection.context_validator import ContextValidator
from backend.clip_selection.duration_validator import DurationValidator
from backend.clip_selection.overlap_remover import OverlapRemover
from backend.clip_selection.window_generator import ClipWindow, WindowGenerator
from backend.transcription.transcript_formatter import Transcript
from backend.viral_detection.candidate_generator import CandidateMoment


@dataclass(frozen=True)
class SelectedClip:
    candidate_id: str
    start_seconds: float
    end_seconds: float
    viral_score: float


class SelectionService:
    def __init__(self, duration_seconds: float = 50.0) -> None:
        self.windows = WindowGenerator(duration_seconds)
        self.boundaries = BoundaryOptimizer()
        self.context = ContextValidator()
        self.duration = DurationValidator(duration_seconds)
        self.overlaps = OverlapRemover()
        self.ranker = CandidateRanker()

    def select(
        self,
        candidates: list[CandidateMoment],
        transcript: Transcript,
        source_duration: float,
    ) -> list[SelectedClip]:
        windows: list[ClipWindow] = []
        for candidate in candidates:
            window = self.windows.generate(candidate, source_duration)
            if window is None:
                continue
            window = self.boundaries.optimize(window, transcript)
            if self.duration.is_valid(window.start_seconds, window.end_seconds) and self.context.is_valid(window, candidate):
                windows.append(window)
        return [
            SelectedClip(window.candidate_id, window.start_seconds, window.end_seconds, window.candidate_score)
            for window in self.ranker.rank(self.overlaps.remove(windows))
        ]
