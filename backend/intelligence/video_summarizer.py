"""Create a global summary from bounded chunk analyses."""

import json

from backend.core.exceptions import IntelligenceError
from backend.intelligence.prompt_manager import SYSTEM_PROMPT
from backend.intelligence.structured_output import require_fields

SUMMARY_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string", "maxLength": 500},
        "global_topics": {"type": "array", "items": {"type": "string"}, "maxItems": 8},
        "important_moments": {"type": "array", "items": {"type": "string"}, "maxItems": 8},
    },
    "required": ["summary", "global_topics", "important_moments"],
    "additionalProperties": False,
}


class VideoSummarizer:
    def __init__(self, client) -> None:
        self.client = client

    def summarize(self, chunk_analyses: list[dict]) -> dict:
        try:
            result = self.client.complete_json(
                SYSTEM_PROMPT,
                'Return concise JSON {"summary": string, "global_topics": [string], "important_moments": [string]} '
                "from these chunk analyses. Preserve meaning and do not invent events:\n"
                + json.dumps(chunk_analyses, ensure_ascii=False),
                SUMMARY_SCHEMA,
            )
            return require_fields(result, "summary", "global_topics", "important_moments")
        except IntelligenceError:
            topics = [topic for analysis in chunk_analyses for topic in analysis.get("topics", [])][:8]
            moments = [analysis.get("summary", "") for analysis in chunk_analyses if analysis.get("summary")][:8]
            return {"summary": "Local transcript analysis completed.", "global_topics": topics, "important_moments": moments}
