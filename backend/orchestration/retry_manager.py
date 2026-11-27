"""Bounded execution helper for recoverable deterministic stages."""

from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


class RetryManager:
    def run(self, operation: Callable[[], T], attempts: int = 2) -> T:
        last_error: Exception | None = None
        for _ in range(attempts):
            try:
                return operation()
            except Exception as error:  # noqa: BLE001 - stage policy retries domain and runtime failures
                last_error = error
        assert last_error is not None
        raise last_error
