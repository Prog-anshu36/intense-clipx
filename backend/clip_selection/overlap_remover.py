"""Remove weaker clip windows that substantially overlap a stronger selection."""

from backend.clip_selection.window_generator import ClipWindow


class OverlapRemover:
    def __init__(self, maximum_overlap_ratio: float = 0.35) -> None:
        self.maximum_overlap_ratio = maximum_overlap_ratio

    def remove(self, windows: list[ClipWindow]) -> list[ClipWindow]:
        accepted: list[ClipWindow] = []
        for window in sorted(windows, key=lambda item: item.candidate_score, reverse=True):
            if all(self._overlap_ratio(window, kept) <= self.maximum_overlap_ratio for kept in accepted):
                accepted.append(window)
        return accepted

    @staticmethod
    def _overlap_ratio(first: ClipWindow, second: ClipWindow) -> float:
        overlap = max(0.0, min(first.end_seconds, second.end_seconds) - max(first.start_seconds, second.start_seconds))
        return overlap / min(first.end_seconds - first.start_seconds, second.end_seconds - second.start_seconds)
