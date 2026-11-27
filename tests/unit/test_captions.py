from backend.captions.caption_generator import CaptionGenerator
from backend.captions.caption_segmenter import CaptionSegmenter
from backend.captions.caption_validator import CaptionValidator
from backend.transcription.transcript_formatter import Transcript, TranscriptSegment, WordTimestamp


def test_caption_generator_uses_word_timestamps_and_karaoke_markup(tmp_path):
    transcript = Transcript(
        language="en",
        language_probability=1.0,
        segments=(
            TranscriptSegment(
                0,
                1,
                "Hello world",
                (WordTimestamp(0, 0.4, "Hello"), WordTimestamp(0.4, 1, "world")),
            ),
        ),
    )
    output = CaptionGenerator().generate(transcript, tmp_path / "captions.ass")

    contents = output.read_text(encoding="utf-8-sig")
    assert "{\\kf40}Hello" in contents
    assert "{\\kf60}world" in contents


def test_caption_groups_are_short_and_time_valid():
    words = [WordTimestamp(float(index), float(index + 1), str(index)) for index in range(8)]
    groups = CaptionSegmenter(maximum_words=7).segment(words)

    assert len(groups) == 2
    assert CaptionValidator().validate_groups(groups)
