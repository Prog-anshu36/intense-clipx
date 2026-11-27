"""Coordinate independent technical and content QC into an approval decision."""

from dataclasses import dataclass
from pathlib import Path

from backend.quality_control.content_reviewer import ContentReviewer
from backend.quality_control.correction_engine import CorrectionEngine
from backend.quality_control.quality_scorer import QualityScorer
from backend.quality_control.technical_validator import TechnicalValidator


@dataclass(frozen=True)
class QualityReport:
    technical_score: float
    content_score: float
    overall_score: float
    status: str
    technical_checks: dict[str, bool]
    content_reason: str
    can_retry: bool


class QCService:
    def __init__(self, technical: TechnicalValidator, reviewer: ContentReviewer) -> None:
        self.technical = technical
        self.reviewer = reviewer
        self.scorer = QualityScorer()
        self.corrections = CorrectionEngine()

    def evaluate(
        self,
        video_path: Path,
        caption_path: Path | None,
        transcript_excerpt: str,
        attempt_count: int = 0,
    ) -> QualityReport:
        technical = self.technical.validate(video_path, caption_path)
        content = self.reviewer.review(transcript_excerpt)
        strict_content_passed = all(content[key] for key in ("opening_natural", "complete", "ending_meaningful", "standalone"))
        scored_content_passed = float(content["score"]) >= 65 and len(transcript_excerpt.split()) >= 12
        content_passed = strict_content_passed or scored_content_passed
        status = "approved" if technical.passed and content_passed else "manual_review"
        return QualityReport(
            technical_score=100.0 if technical.passed else 0.0,
            content_score=float(content["score"]),
            overall_score=self.scorer.overall(technical.passed, float(content["score"])),
            status=status,
            technical_checks=technical.checks,
            content_reason=str(content["reason"]),
            can_retry=self.corrections.can_retry(attempt_count, technical.checks),
        )
