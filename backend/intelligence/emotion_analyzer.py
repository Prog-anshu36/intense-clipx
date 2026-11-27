"""Assess transcript-expressed emotion with explicit uncertainty."""

from backend.intelligence.prompt_manager import SYSTEM_PROMPT, chunk_prompt
from backend.intelligence.structured_output import require_fields
from backend.intelligence.transcript_chunker import TranscriptChunk


class EmotionAnalyzer:
    def __init__(self, client) -> None:
        self.client = client

    def analyze(self, chunk: TranscriptChunk, context: str = "") -> dict:
        result = self.client.complete_json(
            SYSTEM_PROMPT,
            chunk_prompt('Return {"emotions": [{"label": string, "evidence": string, "confidence": number}]}.', chunk.text, context),
        )
        return require_fields(result, "emotions")
