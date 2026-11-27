"""Bounded correction policy; orchestration performs actual retries later."""


class CorrectionEngine:
    maximum_attempts = 2

    def can_retry(self, attempt_count: int, technical_checks: dict[str, bool]) -> bool:
        recoverable = {"captions_present", "black_frames", "duration", "resolution"}
        return attempt_count < self.maximum_attempts and any(
            name in recoverable and not passed for name, passed in technical_checks.items()
        )
