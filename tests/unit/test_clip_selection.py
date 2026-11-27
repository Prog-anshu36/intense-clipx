from backend.clip_selection.selection_service import SelectionService
from backend.transcription.transcript_formatter import Transcript, TranscriptSegment
from backend.viral_detection.candidate_generator import CandidateMoment


def _candidate(identifier, start, end, score, standalone=True):
    return CandidateMoment(identifier, start, end, "Education", "Hook", "Reason", score, {}, standalone)


def test_selection_produces_exact_windows_and_removes_excessive_overlap():
    transcript = Transcript(
        language="en",
        language_probability=1.0,
        segments=tuple(
            TranscriptSegment(start=float(index), end=float(index + 1), text=str(index), words=())
            for index in range(100)
        ),
    )
    selected = SelectionService().select(
        [_candidate("strong", 20, 35, 90), _candidate("overlap", 25, 40, 80), _candidate("separate", 65, 80, 70)],
        transcript,
        source_duration=100,
    )

    assert [clip.candidate_id for clip in selected] == ["strong", "separate"]
    assert all(clip.end_seconds - clip.start_seconds == 50 for clip in selected)


def test_selection_rejects_low_scoring_non_standalone_candidate():
    transcript = Transcript(language="en", language_probability=1.0, segments=(TranscriptSegment(0, 100, "text", ()),))

    assert SelectionService().select([_candidate("bad", 20, 30, 69, standalone=False)], transcript, 100) == []


def test_selection_keeps_high_scoring_conservative_candidate_and_its_full_range():
    transcript = Transcript(language="en", language_probability=1.0, segments=(TranscriptSegment(0, 100, "text", ()),))

    selected = SelectionService().select([_candidate("review", 10, 60, 80, standalone=False)], transcript, 100)

    assert len(selected) == 1
    assert selected[0].start_seconds == 10
