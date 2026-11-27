"""Create bounded candidate moments from timestamp-labelled transcript text."""

from dataclasses import dataclass
from uuid import uuid4

from backend.core.exceptions import IntelligenceError
from backend.intelligence.prompt_manager import SYSTEM_PROMPT, chunk_prompt
from backend.intelligence.structured_output import require_fields
from backend.intelligence.transcript_chunker import TranscriptChunk


@dataclass(frozen=True)
class CandidateMoment:
    candidate_id: str
    start_seconds: float
    end_seconds: float
    category: str
    hook: str
    reason: str
    score: float
    score_breakdown: dict[str, float]
    standalone: bool


class CandidateGenerator:
    def __init__(self, client) -> None:
        self.client = client

    def generate(self, chunk: TranscriptChunk, score: float, breakdown: dict[str, float], standalone: bool) -> CandidateMoment:
        result = self.client.complete_json(
            SYSTEM_PROMPT,
            chunk_prompt(
                'Using only the supplied timestamp labels, return {"start_seconds": number, "end_seconds": number, "category": string, "hook": string, "reason": string}.',
                chunk.text,
            ),
        )
        require_fields(result, "start_seconds", "end_seconds", "category", "hook", "reason")
        start = float(result["start_seconds"])
        end = float(result["end_seconds"])
        if not (chunk.start_seconds <= start < end <= chunk.end_seconds):
            raise IntelligenceError("Candidate timestamps fall outside the analyzed transcript chunk.")
        return CandidateMoment(str(uuid4()), start, end, str(result["category"]), str(result["hook"]), str(result["reason"]), score, breakdown, standalone)
