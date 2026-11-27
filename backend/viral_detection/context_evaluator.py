"""Assess independent understandability and conclusion strength."""

from backend.intelligence.prompt_manager import SYSTEM_PROMPT, chunk_prompt
from backend.intelligence.structured_output import require_fields


class ContextEvaluator:
    def __init__(self, client) -> None:
        self.client = client

    def analyze(self, text: str) -> dict:
        result = self.client.complete_json(
            SYSTEM_PROMPT,
            chunk_prompt('Return {"context_score": number, "conclusion_score": number, "standalone": boolean, "reason": string}.', text),
        )
        return require_fields(result, "context_score", "conclusion_score", "standalone", "reason")
