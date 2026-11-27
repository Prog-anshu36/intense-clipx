from backend.intelligence.transcript_chunker import TranscriptChunk
from backend.viral_detection.viral_analysis_service import ViralAnalysisService
from backend.viral_detection.viral_scorer import ViralScorer


class FakeClient:
    def complete_json(self, _, prompt):
        if "start_seconds" in prompt:
            return {"start_seconds": 10.0, "end_seconds": 25.0, "category": "Education", "hook": "A useful truth", "reason": "Clear explanation."}
        if "context_score" in prompt:
            return {"context_score": 90, "conclusion_score": 80, "standalone": True, "reason": "Complete thought."}
        return {"score": 80, "evidence": ["Transcript evidence."]}


def test_viral_analysis_produces_bounded_explainable_candidate():
    candidate = ViralAnalysisService(FakeClient()).analyze(
        TranscriptChunk(index=0, start_seconds=10.0, end_seconds=30.0, text="[10.000-30.000] Useful advice.")
    )

    assert candidate.start_seconds == 10
    assert candidate.end_seconds == 25
    assert candidate.score == 81
    assert candidate.standalone is True


def test_viral_score_uses_configured_default_weights():
    score = ViralScorer().score(
        {"hook": 100, "emotion": 0, "story": 0, "information": 0, "curiosity": 0, "context": 0, "conclusion": 0}
    )

    assert score == 20
