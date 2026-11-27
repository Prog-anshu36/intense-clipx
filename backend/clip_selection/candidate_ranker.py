"""Rank valid clip windows by their explainable candidate score."""

from backend.clip_selection.window_generator import ClipWindow


class CandidateRanker:
    def rank(self, windows: list[ClipWindow]) -> list[ClipWindow]:
        return sorted(windows, key=lambda item: item.candidate_score, reverse=True)
