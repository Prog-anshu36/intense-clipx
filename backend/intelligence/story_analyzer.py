"""Identify stated storytelling structure without inventing events."""

from backend.intelligence.prompt_manager import SYSTEM_PROMPT, chunk_prompt
from backend.intelligence.structured_output import require_fields
from backend.intelligence.transcript_chunker import TranscriptChunk


class StoryAnalyzer:
    def __init__(self, client) -> None:
        self.client = client

    def analyze(self, chunk: TranscriptChunk, context: str = "") -> dict:
        result = self.client.complete_json(
            SYSTEM_PROMPT,
            chunk_prompt('Return {"stories": [{"setup": string, "turning_point": string, "outcome": string}]}.', chunk.text, context),
        )
        return require_fields(result, "stories")
