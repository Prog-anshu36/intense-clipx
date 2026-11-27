"""Shift a fixed window to the nearest transcript-segment boundary."""

from backend.clip_selection.window_generator import ClipWindow
from backend.transcription.transcript_formatter import Transcript


class BoundaryOptimizer:
    def optimize(self, window: ClipWindow, transcript: Transcript) -> ClipWindow:
        duration = window.end_seconds - window.start_seconds
        nearby_starts = [segment.start for segment in transcript.segments if abs(segment.start - window.start_seconds) <= 3]
        if not nearby_starts:
            return window
        best_start = min(nearby_starts, key=lambda value: abs(value - window.start_seconds))
        if best_start < 0 or best_start + duration > transcript.segments[-1].end:
            return window
        return ClipWindow(window.candidate_id, best_start, best_start + duration, window.candidate_score)
