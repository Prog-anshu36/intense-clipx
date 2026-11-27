"""Bounded render coordinator for CPU-conscious local processing."""

from collections.abc import Callable
from pathlib import Path
from threading import BoundedSemaphore


class RenderManager:
    def __init__(self, maximum_parallel_renders: int = 1) -> None:
        if maximum_parallel_renders < 1:
            raise ValueError("At least one render slot is required.")
        self._slots = BoundedSemaphore(maximum_parallel_renders)

    def run(self, operation: Callable[[], Path]) -> Path:
        with self._slots:
            return operation()
