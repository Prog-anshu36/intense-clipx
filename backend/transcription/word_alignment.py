"""Expose whether word-level timing is sufficient for animated captions."""

from backend.transcription.transcript_formatter import Transcript


class WordAlignment:
    def has_word_timestamps(self, transcript: Transcript) -> bool:
        return bool(transcript.segments) and all(segment.words for segment in transcript.segments)
