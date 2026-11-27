"""Coordinate evidence-based viral candidate analysis for transcript chunks."""

from backend.intelligence.transcript_chunker import TranscriptChunk
from backend.viral_detection.candidate_generator import CandidateGenerator, CandidateMoment
from backend.viral_detection.context_evaluator import ContextEvaluator
from backend.viral_detection.curiosity_detector import CuriosityDetector
from backend.viral_detection.educational_detector import EducationalDetector
from backend.viral_detection.emotional_detector import EmotionalDetector
from backend.viral_detection.hook_detector import HookDetector
from backend.viral_detection.storytelling_detector import StorytellingDetector
from backend.viral_detection.viral_scorer import ViralScorer


class ViralAnalysisService:
    def __init__(self, client, scorer: ViralScorer | None = None) -> None:
        self.hook = HookDetector(client)
        self.emotion = EmotionalDetector(client)
        self.story = StorytellingDetector(client)
        self.education = EducationalDetector(client)
        self.curiosity = CuriosityDetector(client)
        self.context = ContextEvaluator(client)
        self.generator = CandidateGenerator(client)
        self.scorer = scorer or ViralScorer()

    def analyze(self, chunk: TranscriptChunk) -> CandidateMoment:
        hook = self.hook.analyze(chunk.text)
        emotion = self.emotion.analyze(chunk.text)
        story = self.story.analyze(chunk.text)
        education = self.education.analyze(chunk.text)
        curiosity = self.curiosity.analyze(chunk.text)
        context = self.context.analyze(chunk.text)
        breakdown = {
            "hook": float(hook["score"]),
            "emotion": float(emotion["score"]),
            "story": float(story["score"]),
            "information": float(education["score"]),
            "curiosity": float(curiosity["score"]),
            "context": float(context["context_score"]),
            "conclusion": float(context["conclusion_score"]),
        }
        return self.generator.generate(chunk, self.scorer.score(breakdown), breakdown, bool(context["standalone"]))
