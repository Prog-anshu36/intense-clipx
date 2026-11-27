"""Detect opening-hook strength from explicit transcript evidence."""

from backend.intelligence.prompt_manager import SYSTEM_PROMPT, chunk_prompt
from backend.intelligence.structured_output import require_fields


class HookDetector:
    def __init__(self, client) -> None:
        self.client = client

    def analyze(self, text: str) -> dict:
        result = self.client.complete_json(SYSTEM_PROMPT, chunk_prompt('Return {"score": number, "evidence": [string]}; score opening-hook strength 0-100.', text))
        return require_fields(result, "score", "evidence")
