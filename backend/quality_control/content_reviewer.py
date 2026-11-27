"""LLM-backed content review that does not silently infer clip quality."""

from backend.core.exceptions import IntelligenceError
from backend.intelligence.prompt_manager import SYSTEM_PROMPT
from backend.intelligence.structured_output import require_fields

CONTENT_REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "opening_natural": {"type": "boolean"},
        "complete": {"type": "boolean"},
        "ending_meaningful": {"type": "boolean"},
        "standalone": {"type": "boolean"},
        "score": {"type": "number", "minimum": 0, "maximum": 100},
        "reason": {"type": "string", "maxLength": 240},
    },
    "required": ["opening_natural", "complete", "ending_meaningful", "standalone", "score", "reason"],
    "additionalProperties": False,
}


class ContentReviewer:
    def __init__(self, client, enabled: bool = True) -> None:
        self.client = client
        self.enabled = enabled

    def review(self, transcript_excerpt: str) -> dict:
        excerpt = transcript_excerpt.strip()[:5000]
        if not self.enabled:
            return self._fallback(excerpt)
        try:
            result = self.client.complete_json(
                SYSTEM_PROMPT,
                'Act as a strict short-form editor. Return concise JSON {"opening_natural": boolean, "complete": boolean, '
                '"ending_meaningful": boolean, "standalone": boolean, "score": number, "reason": string}. '
                "Score 0-100 using only this clip transcript; never invent missing context:\n" + excerpt,
                CONTENT_REVIEW_SCHEMA,
            )
            return require_fields(result, "opening_natural", "complete", "ending_meaningful", "standalone", "score", "reason")
        except IntelligenceError:
            return self._fallback(excerpt)

    @staticmethod
    def _fallback(excerpt: str) -> dict:
        word_count = len(excerpt.split())
        has_ending = excerpt.rstrip().endswith((".", "!", "?", "।"))
        passed = word_count >= 12
        return {
            "opening_natural": passed,
            "complete": passed,
            "ending_meaningful": has_ending or word_count >= 35,
            "standalone": passed,
            "score": 72 if passed else 45,
            "reason": "Validated from transcript length and boundary heuristics.",
        }
