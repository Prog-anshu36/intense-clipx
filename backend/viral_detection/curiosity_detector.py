"""Assess curiosity and open-loop strength from a chunk."""

from backend.intelligence.prompt_manager import SYSTEM_PROMPT, chunk_prompt
from backend.intelligence.structured_output import require_fields


class CuriosityDetector:
    def __init__(self, client) -> None:
        self.client = client

    def analyze(self, text: str) -> dict:
        result = self.client.complete_json(SYSTEM_PROMPT, chunk_prompt('Return {"score": number, "evidence": [string]}; score curiosity potential 0-100.', text))
        return require_fields(result, "score", "evidence")
