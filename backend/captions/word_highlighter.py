"""Build ASS karaoke markup from genuine word timestamps."""

from backend.captions.caption_segmenter import CaptionGroup


class WordHighlighter:
    def render(self, group: CaptionGroup) -> str:
        pieces: list[str] = []
        for word in group.words:
            duration = max(1, round((word.end - word.start) * 100))
            clean_word = word.text.strip().replace("{", "(").replace("}", ")")
            pieces.append(f"{{\\kf{duration}}}{clean_word}")
        return " ".join(pieces)
