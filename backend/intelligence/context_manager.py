"""Carry concise prior analysis between overlapping transcript chunks."""


class ContextManager:
    def __init__(self) -> None:
        self._summary = ""

    def context(self) -> str:
        return self._summary

    def update(self, result: dict) -> None:
        summary = result.get("summary")
        if isinstance(summary, str) and summary.strip():
            self._summary = summary.strip()
