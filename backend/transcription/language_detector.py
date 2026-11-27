"""Read the language inference emitted by faster-whisper."""

from backend.transcription.transcript_formatter import Transcript


class LanguageDetector:
    def detect(self, transcript: Transcript) -> tuple[str, float | None]:
        return transcript.language, transcript.language_probability
