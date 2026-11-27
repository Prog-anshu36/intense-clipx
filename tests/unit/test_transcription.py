from backend.transcription.timestamp_processor import TimestampProcessor
from backend.transcription.transcript_formatter import Transcript, TranscriptSegment, WordTimestamp
from backend.transcription.transcription_service import TranscriptionService
from backend.transcription.word_alignment import WordAlignment


class FakeWhisperEngine:
    def transcribe(self, _, language=None):
        return Transcript(
            language=language or "en",
            language_probability=0.99,
            segments=(
                TranscriptSegment(
                    start=0.0,
                    end=1.0,
                    text="Hello world.",
                    words=(
                        WordTimestamp(start=0.0, end=0.4, text=" Hello", probability=0.99),
                        WordTimestamp(start=0.45, end=1.0, text=" world.", probability=0.98),
                    ),
                ),
            ),
        )


def test_transcription_service_persists_timestamped_transcript(tmp_path):
    service = TranscriptionService(FakeWhisperEngine(), tmp_path)

    transcript = service.transcribe("job-1", tmp_path / "audio.wav")

    assert transcript.language == "en"
    assert WordAlignment().has_word_timestamps(transcript)
    content = (tmp_path / "transcripts" / "job-1.json").read_text(encoding="utf-8")
    assert "Hello world." in content


def test_timestamp_validation_rejects_out_of_order_segments():
    invalid = Transcript(
        language="en",
        language_probability=1.0,
        segments=(
            TranscriptSegment(start=1.0, end=2.0, text="Second.", words=()),
            TranscriptSegment(start=0.0, end=0.5, text="First.", words=()),
        ),
    )

    try:
        TimestampProcessor().validate(invalid)
    except ValueError as error:
        assert "out of order" in str(error)
    else:
        raise AssertionError("Out-of-order timestamps must be rejected.")


def test_timestamp_validation_repairs_small_adjacent_overlap():
    transcript = Transcript(
        language="en",
        language_probability=1.0,
        segments=(
            TranscriptSegment(0.0, 2.0, "First.", (WordTimestamp(0.0, 2.0, " First."),)),
            TranscriptSegment(1.95, 3.0, "Second.", (WordTimestamp(1.95, 3.0, " Second."),)),
        ),
    )

    repaired = TimestampProcessor().validate(transcript)

    assert repaired.segments[1].start == 2.0
    assert repaired.segments[1].words[0].start == 2.0
