from backend.quality_control.caption_validator import CaptionValidator
from backend.quality_control.correction_engine import CorrectionEngine
from backend.quality_control.duration_checker import DurationChecker
from backend.quality_control.qc_service import QCService
from backend.quality_control.technical_validator import TechnicalReport


class PassingTechnicalValidator:
    def validate(self, *_):
        return TechnicalReport(True, {"duration": True, "resolution": True, "captions_present": True})


class FailingTechnicalValidator:
    def validate(self, *_):
        return TechnicalReport(False, {"duration": False, "resolution": True, "captions_present": True})


class FakeReviewer:
    def review(self, _):
        return {
            "opening_natural": True,
            "complete": True,
            "ending_meaningful": True,
            "standalone": True,
            "score": 92,
            "reason": "Complete explanation.",
        }


class ConservativeReviewer:
    def review(self, _):
        return {
            "opening_natural": True,
            "complete": False,
            "ending_meaningful": False,
            "standalone": False,
            "score": 72,
            "reason": "Conservative model assessment.",
        }


def test_quality_control_requires_technical_success_for_approval(tmp_path):
    approved = QCService(PassingTechnicalValidator(), FakeReviewer()).evaluate(tmp_path / "clip.mp4", None, "Transcript.")
    rejected = QCService(FailingTechnicalValidator(), FakeReviewer()).evaluate(tmp_path / "clip.mp4", None, "Transcript.")

    assert approved.status == "approved"
    assert approved.overall_score == 92
    assert rejected.status == "manual_review"
    assert rejected.overall_score == 0


def test_duration_and_retry_policy_are_bounded():
    assert DurationChecker().check(50.0)
    assert not DurationChecker().check(49.8)
    assert CorrectionEngine().can_retry(1, {"duration": False})
    assert not CorrectionEngine().can_retry(2, {"duration": False})


def test_quality_control_accepts_sufficient_high_score_transcript_when_boolean_review_is_conservative(tmp_path):
    report = QCService(PassingTechnicalValidator(), ConservativeReviewer()).evaluate(
        tmp_path / "clip.mp4", None, "This complete clip transcript contains enough words to make a useful review decision."
    )

    assert report.status == "approved"


def test_ass_caption_artifact_requires_valid_timed_dialogue(tmp_path):
    captions = tmp_path / "captions.ass"
    captions.write_text(
        "[V4+ Styles]\n[Events]\n"
        "Dialogue: 0,0:00:00.00,0:00:01.00,Default,,0,0,0,,Visible caption",
        encoding="utf-8-sig",
    )

    assert CaptionValidator().validate(captions)
