"""Structured, serializable transcription records."""

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class WordTimestamp:
    start: float
    end: float
    text: str
    probability: float | None = None


@dataclass(frozen=True)
class TranscriptSegment:
    start: float
    end: float
    text: str
    words: tuple[WordTimestamp, ...]
    average_log_probability: float | None = None
    no_speech_probability: float | None = None


@dataclass(frozen=True)
class Transcript:
    language: str
    language_probability: float | None
    segments: tuple[TranscriptSegment, ...]

    def to_dict(self) -> dict:
        return asdict(self)
