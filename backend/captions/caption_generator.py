"""Generate ASS captions from transcript word timestamps."""

from pathlib import Path

from backend.captions.caption_presets import DEFAULT_CAPTION_PRESET, CaptionPreset
from backend.captions.caption_segmenter import CaptionSegmenter
from backend.captions.caption_styler import CaptionStyler
from backend.captions.caption_synchronizer import ass_timestamp
from backend.captions.caption_validator import CaptionValidator
from backend.captions.word_highlighter import WordHighlighter
from backend.transcription.transcript_formatter import Transcript


class CaptionGenerator:
    def generate(self, transcript: Transcript, destination: Path, preset: CaptionPreset = DEFAULT_CAPTION_PRESET) -> Path:
        words = [word for segment in transcript.segments for word in segment.words]
        groups = CaptionSegmenter(preset.maximum_words).segment(words)
        if not CaptionValidator().validate_groups(groups):
            raise ValueError("Captions require valid non-overlapping word timestamps.")
        lines = [CaptionStyler().header(preset)]
        highlighter = WordHighlighter()
        for group in groups:
            lines.append(
                f"Dialogue: 0,{ass_timestamp(group.start_seconds)},{ass_timestamp(group.end_seconds)},Default,,0,0,0,,{highlighter.render(group)}"
            )
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text("\n".join(lines), encoding="utf-8-sig")
        return destination
