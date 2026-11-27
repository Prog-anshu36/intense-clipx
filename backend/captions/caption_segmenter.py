"""Group timestamped words into short, mobile-readable caption groups."""

from dataclasses import dataclass

from backend.transcription.transcript_formatter import WordTimestamp


@dataclass(frozen=True)
class CaptionGroup:
    start_seconds: float
    end_seconds: float
    words: tuple[WordTimestamp, ...]


class CaptionSegmenter:
    def __init__(self, maximum_words: int = 7, maximum_characters: int = 42, maximum_gap: float = 0.7) -> None:
        self.maximum_words = maximum_words
        self.maximum_characters = maximum_characters
        self.maximum_gap = maximum_gap

    def segment(self, words: list[WordTimestamp]) -> list[CaptionGroup]:
        groups: list[CaptionGroup] = []
        current: list[WordTimestamp] = []
        for word in words:
            candidate_characters = sum(len(item.text.strip()) for item in current) + len(word.text.strip()) + len(current)
            gap = word.start - current[-1].end if current else 0.0
            if current and (
                len(current) >= self.maximum_words
                or candidate_characters > self.maximum_characters
                or gap > self.maximum_gap
            ):
                groups.append(CaptionGroup(current[0].start, current[-1].end, tuple(current)))
                current = []
            current.append(word)
            if word.text.rstrip().endswith((".", "?", "!", "।")) and len(current) >= 3:
                groups.append(CaptionGroup(current[0].start, current[-1].end, tuple(current)))
                current = []
        if current:
            groups.append(CaptionGroup(current[0].start, current[-1].end, tuple(current)))
        return groups
