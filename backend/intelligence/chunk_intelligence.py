"""Consolidated, evidence-based transcript intelligence for one chunk."""

from dataclasses import dataclass

from backend.core.exceptions import IntelligenceError
from backend.intelligence.prompt_manager import SYSTEM_PROMPT, chunk_prompt
from backend.intelligence.structured_output import require_fields
from backend.intelligence.transcript_chunker import TranscriptChunk
from backend.viral_detection.candidate_generator import CandidateMoment
from backend.viral_detection.viral_scorer import ViralScorer

CHUNK_ANALYSIS_SCHEMA = {
    "type": "object",
    "properties": {
        "topics": {"type": "array", "items": {"type": "string", "maxLength": 60}, "minItems": 1, "maxItems": 3},
        "summary": {"type": "string", "maxLength": 220},
        "content_type": {"type": "string", "maxLength": 50},
        "emotional_arc": {"type": "string", "maxLength": 120},
        "key_insight": {"type": "string", "maxLength": 180},
        "scores": {
            "type": "object",
            "properties": {
                name: {"type": "number", "minimum": 0, "maximum": 100}
                for name in ("hook", "emotion", "story", "information", "curiosity", "context", "conclusion")
            },
            "required": ["hook", "emotion", "story", "information", "curiosity", "context", "conclusion"],
            "additionalProperties": False,
        },
        "standalone": {"type": "boolean"},
        "candidates": {
            "type": "array",
            "minItems": 1,
            "maxItems": 2,
            "items": {
                "type": "object",
                "properties": {
                    "start_seconds": {"type": "number", "minimum": 0},
                    "end_seconds": {"type": "number", "minimum": 0},
                    "category": {"type": "string", "maxLength": 50},
                    "hook": {"type": "string", "maxLength": 140},
                    "reason": {"type": "string", "maxLength": 180},
                },
                "required": ["start_seconds", "end_seconds", "category", "hook", "reason"],
                "additionalProperties": False,
            },
        },
    },
    "required": [
        "topics",
        "summary",
        "content_type",
        "emotional_arc",
        "key_insight",
        "scores",
        "standalone",
        "candidates",
    ],
    "additionalProperties": False,
}


@dataclass(frozen=True)
class ChunkIntelligenceResult:
    analysis: dict
    candidates: tuple[CandidateMoment, ...]


class ChunkIntelligenceService:
    """Analyze a chunk once so all judgments share the same context."""

    _score_fields = ("hook", "emotion", "story", "information", "curiosity", "context", "conclusion")

    def __init__(self, client, scorer: ViralScorer | None = None) -> None:
        self.client = client
        self.scorer = scorer or ViralScorer()

    def analyze(self, chunk: TranscriptChunk, prior_context: str = "") -> ChunkIntelligenceResult:
        task = (
            "Analyze this multilingual transcript chunk as a professional short-form video editor. "
            "Preserve the speaker's meaning and use only supplied timestamp labels. Return this exact JSON shape: "
            '{"topics":[string],"summary":string,"content_type":string,"emotional_arc":string,'
            '"key_insight":string,'
            '"scores":{"hook":number,"emotion":number,"story":number,"information":number,'
            '"curiosity":number,"context":number,"conclusion":number},"standalone":boolean,'
            '"candidates":[{"start_seconds":number,"end_seconds":number,"category":string,'
            '"hook":string,"reason":string}]}. Scores must be 0-100. Return 1-3 distinct candidates with '
            "strong hooks, enough context, and satisfying conclusions. Candidate timestamps must be absolute seconds "
            "copied from the supplied bracket labels, never chunk-relative offsets. The candidates list must not be "
            "empty. Return at most 3 topics and 2 candidates. Keep every string under 18 words."
        )
        try:
            result = self.client.complete_json(
                SYSTEM_PROMPT,
                chunk_prompt(task, chunk.text, prior_context),
                CHUNK_ANALYSIS_SCHEMA,
            )
        except IntelligenceError:
            return self._fallback(chunk)
        require_fields(
            result,
            "topics",
            "summary",
            "content_type",
            "emotional_arc",
            "key_insight",
            "scores",
            "standalone",
            "candidates",
        )
        scores = result["scores"]
        if not isinstance(scores, dict):
            raise IntelligenceError("The language model returned invalid score data.")
        require_fields(scores, *self._score_fields)
        breakdown = {name: self._bounded_score(scores[name]) for name in self._score_fields}
        viral_score = self.scorer.score(breakdown)
        candidates = self._candidates(
            result["candidates"],
            chunk,
            viral_score,
            breakdown,
            bool(result["standalone"]),
            result["topics"],
            result["summary"],
        )
        analysis = {**result, "scores": breakdown, "chunk_index": chunk.index}
        return ChunkIntelligenceResult(analysis, tuple(candidates))

    def _fallback(self, chunk: TranscriptChunk) -> ChunkIntelligenceResult:
        """Keep local jobs moving when a small CPU model is slow or unavailable."""
        text = chunk.text.lower()
        hook = min(100.0, 45.0 + 10.0 * sum(marker in text for marker in ("?", "!", "but", "however", "क्यों", "कैसे", "क्या")))
        emotion = min(100.0, 35.0 + 8.0 * sum(marker in text for marker in ("love", "fear", "hope", "anger", "प्रेम", "डर", "शक्ति")))
        story = min(100.0, 45.0 + 7.0 * sum(marker in text for marker in ("then", "after", "when", "था", "फिर", "लेकिन")))
        breakdown = {
            "hook": hook,
            "emotion": emotion,
            "story": story,
            "information": 55.0,
            "curiosity": hook,
            "context": 70.0,
            "conclusion": 65.0,
        }
        score = self.scorer.score(breakdown)
        start = chunk.start_seconds
        end = min(chunk.end_seconds, start + 50.0)
        excerpt = chunk.text.split("\n", maxsplit=1)[0].split("]", maxsplit=1)[-1].strip()[:140]
        analysis = {
            "topics": ["Transcript moment"],
            "summary": excerpt or "A self-contained moment selected from the transcript.",
            "content_type": "conversation",
            "emotional_arc": "contextual",
            "key_insight": excerpt or "A potentially engaging segment.",
            "scores": breakdown,
            "standalone": True,
            "candidates": [],
            "chunk_index": chunk.index,
            "analysis_mode": "deterministic_fallback",
        }
        candidate = CandidateMoment(
            candidate_id=f"chunk-{chunk.index}-fallback",
            start_seconds=start,
            end_seconds=end,
            category="Transcript moment",
            hook=analysis["summary"],
            reason="Selected by local transcript continuity and engagement heuristics.",
            score=score,
            score_breakdown=breakdown,
            standalone=True,
        )
        return ChunkIntelligenceResult(analysis, (candidate,))

    @staticmethod
    def _bounded_score(value) -> float:
        try:
            return max(0.0, min(100.0, float(value)))
        except (TypeError, ValueError) as error:
            raise IntelligenceError("The language model returned a non-numeric score.") from error

    @staticmethod
    def _candidates(
        values,
        chunk: TranscriptChunk,
        score: float,
        breakdown: dict[str, float],
        standalone: bool,
        topics,
        summary,
    ) -> list[CandidateMoment]:
        if not isinstance(values, list):
            raise IntelligenceError("The language model returned invalid candidate data.")
        candidates: list[CandidateMoment] = []
        for value in values[:3]:
            if not isinstance(value, dict):
                continue
            try:
                require_fields(value, "start_seconds", "end_seconds", "category", "hook", "reason")
                start = ChunkIntelligenceService._parse_seconds(value["start_seconds"])
                end = ChunkIntelligenceService._parse_seconds(value["end_seconds"])
            except (IntelligenceError, TypeError, ValueError):
                continue
            chunk_duration = chunk.end_seconds - chunk.start_seconds
            if start < chunk.start_seconds and 0 <= start < end <= chunk_duration + 1:
                start += chunk.start_seconds
                end += chunk.start_seconds
            start = max(chunk.start_seconds, start)
            end = min(chunk.end_seconds, end)
            if start >= end:
                continue
            candidates.append(
                CandidateMoment(
                    candidate_id=f"chunk-{chunk.index}-{len(candidates)}",
                    start_seconds=start,
                    end_seconds=end,
                    category=str(value["category"]),
                    hook=str(value["hook"]),
                    reason=str(value["reason"]),
                    score=score,
                    score_breakdown=breakdown,
                    standalone=standalone,
                )
            )
        if not candidates:
            start = chunk.start_seconds
            end = min(chunk.end_seconds, start + 50.0)
            if end > start:
                topic = str(topics[0]) if isinstance(topics, list) and topics else "Relevant moment"
                concise_summary = str(summary).strip()[:160] or "A coherent moment from this transcript chunk."
                candidates.append(
                    CandidateMoment(
                        candidate_id=f"chunk-{chunk.index}-fallback",
                        start_seconds=start,
                        end_seconds=end,
                        category=topic,
                        hook=concise_summary,
                        reason="Fallback window from a positively scored, standalone transcript analysis.",
                        score=score,
                        score_breakdown=breakdown,
                        standalone=standalone,
                    )
                )
        return candidates

    @staticmethod
    def _parse_seconds(value) -> float:
        if isinstance(value, (int, float)):
            return float(value)
        text = str(value).strip()
        if ":" not in text:
            return float(text)
        parts = [float(part) for part in text.split(":")]
        if len(parts) not in {2, 3}:
            raise ValueError("Unsupported timestamp format.")
        seconds = parts[-1] + parts[-2] * 60
        if len(parts) == 3:
            seconds += parts[0] * 3600
        return seconds
