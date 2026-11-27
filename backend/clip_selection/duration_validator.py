"""Hard duration invariant for selected and rendered clips."""


class DurationValidator:
    def __init__(self, required_seconds: float = 50.0, tolerance: float = 0.001) -> None:
        self.required_seconds = required_seconds
        self.tolerance = tolerance

    def is_valid(self, start_seconds: float, end_seconds: float) -> bool:
        return abs((end_seconds - start_seconds) - self.required_seconds) <= self.tolerance
