from backend.core.exceptions import IntelligenceError
from backend.intelligence.chunk_intelligence import ChunkIntelligenceService
from backend.intelligence.context_manager import ContextManager
from backend.intelligence.structured_output import parse_json_object
from backend.intelligence.topic_analyzer import TopicAnalyzer
from backend.intelligence.transcript_chunker import TranscriptChunker
from backend.intelligence.video_summarizer import VideoSummarizer
from backend.transcription.transcript_formatter import Transcript, TranscriptSegment


class FakeClient:
    def complete_json(self, _, prompt, schema=None):
        if "global_topics" in prompt:
            return {"summary": "Global summary.", "global_topics": ["business"], "important_moments": ["advice"]}
        return {"topics": ["business"], "summary": "A useful explanation."}


def test_chunker_preserves_overlap_and_topic_context():
    transcript = Transcript(
        language="en",
        language_probability=1.0,
        segments=tuple(
            TranscriptSegment(start=float(index), end=float(index + 1), text=f"segment {index}", words=())
            for index in range(5)
        ),
    )
    chunks = TranscriptChunker(max_characters=20, overlap_segments=1).chunk(transcript)

    assert len(chunks) > 1
    assert chunks[0].end_seconds >= chunks[1].start_seconds
    context = ContextManager()
    result = TopicAnalyzer(FakeClient()).analyze(chunks[0], context.context())
    context.update(result)
    assert context.context() == "A useful explanation."


def test_video_summary_requires_global_contract():
    summary = VideoSummarizer(FakeClient()).summarize([{"topics": ["business"]}])

    assert summary["global_topics"] == ["business"]


def test_json_parser_accepts_a_fenced_or_prefixed_object():
    assert parse_json_object("```json\n{\"ready\": true}\n```") == {"ready": True}
    assert parse_json_object("Result: {\"ready\": true}") == {"ready": True}


def test_consolidated_intelligence_returns_multiple_scored_candidates():
    class ConsolidatedClient:
        def complete_json(self, *_):
            return {
                "topics": ["courage"],
                "summary": "A complete dramatic exchange.",
                "content_type": "story",
                "emotional_arc": "fear to hope",
                "key_insight": "Courage changes the outcome.",
                "claims": ["Courage changes the outcome."],
                "questions": [],
                "conclusions": ["The character chooses courage."],
                "stories": [{"setup": "A threat", "turning_point": "A choice", "outcome": "Courage"}],
                "emotions": [{"label": "hope", "evidence": "The choice", "confidence": 0.9}],
                "scores": {
                    "hook": 90,
                    "emotion": 80,
                    "story": 85,
                    "information": 40,
                    "curiosity": 75,
                    "context": 90,
                    "conclusion": 85,
                },
                "standalone": True,
                "candidates": [
                    {
                        "start_seconds": 10,
                        "end_seconds": 35,
                        "category": "Story",
                        "hook": "A difficult choice",
                        "reason": "Complete emotional turn.",
                    },
                    {
                        "start_seconds": 40,
                        "end_seconds": 65,
                        "category": "Emotion",
                        "hook": "The consequence",
                        "reason": "Strong conclusion.",
                    },
                ],
            }

    result = ChunkIntelligenceService(ConsolidatedClient()).analyze(
        TranscriptChunker(max_characters=100, overlap_segments=0).chunk(
            Transcript(
                language="hi",
                language_probability=1.0,
                segments=(TranscriptSegment(10, 65, "A dramatic exchange.", words=()),),
            )
        )[0]
    )

    assert len(result.candidates) == 2
    assert result.candidates[0].score > 70
    assert result.analysis["chunk_index"] == 0


def test_consolidated_intelligence_falls_back_when_candidate_timestamps_are_unusable():
    class InvalidTimestampClient:
        def complete_json(self, *_):
            return {
                "topics": ["story"],
                "summary": "A coherent story moment.",
                "content_type": "story",
                "emotional_arc": "tension to relief",
                "key_insight": "The character resolves the conflict.",
                "claims": [],
                "questions": [],
                "conclusions": [],
                "stories": [],
                "emotions": [],
                "scores": {
                    "hook": 70,
                    "emotion": 70,
                    "story": 70,
                    "information": 70,
                    "curiosity": 70,
                    "context": 70,
                    "conclusion": 70,
                },
                "standalone": True,
                "candidates": [{"start_seconds": "bad", "end_seconds": "bad"}],
            }

    chunk = TranscriptChunker(max_characters=100, overlap_segments=0).chunk(
        Transcript(
            language="hi",
            language_probability=1.0,
            segments=(TranscriptSegment(100, 170, "A coherent story.", words=()),),
        )
    )[0]
    result = ChunkIntelligenceService(InvalidTimestampClient()).analyze(chunk)

    assert result.candidates[0].start_seconds == 100
    assert result.candidates[0].end_seconds == 150


def test_consolidated_intelligence_uses_local_fallback_when_model_fails():
    class UnavailableClient:
        def complete_json(self, *_):
            raise IntelligenceError("unavailable")

    chunk = TranscriptChunker(max_characters=100, overlap_segments=0).chunk(
        Transcript(
            language="en",
            language_probability=1.0,
            segments=(TranscriptSegment(10, 70, "Why this moment matters.", words=()),),
        )
    )[0]
    result = ChunkIntelligenceService(UnavailableClient()).analyze(chunk)

    assert result.analysis["analysis_mode"] == "deterministic_fallback"
    assert result.candidates[0].start_seconds == 10
