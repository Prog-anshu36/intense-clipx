"""Validate the hard 50-second output duration invariant."""


class DurationChecker:
    def __init__(self, target_seconds: float = 50.0, tolerance: float = 0.05) -> None:
        self.target_seconds = target_seconds
        self.tolerance = tolerance

    def check(self, duration_seconds: float) -> bool:
        return abs(duration_seconds - self.target_seconds) <= self.tolerance
