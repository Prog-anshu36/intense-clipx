"""Coordinate transcription validation and immutable JSON persistence."""

import json
from pathlib import Path

from backend.storage.path_manager import PathManager
from backend.transcription.language_detector import LanguageDetector
from backend.transcription.speaker_detector import SpeakerDetector
from backend.transcription.timestamp_processor import TimestampProcessor
from backend.transcription.transcript_formatter import Transcript, TranscriptSegment, WordTimestamp
from backend.transcription.whisper_engine import WhisperEngine
from backend.transcription.word_alignment import WordAlignment


class TranscriptionService:
    def __init__(self, engine: WhisperEngine, storage_root: Path) -> None:
        self.engine = engine
        self.paths = PathManager(storage_root)
        self.timestamps = TimestampProcessor()
        self.languages = LanguageDetector()
        self.speakers = SpeakerDetector()
        self.alignment = WordAlignment()

    def transcribe(self, job_id: str, audio_path: Path, language: str | None = None) -> Transcript:
        transcript = self.engine.transcribe(audio_path, language)
        transcript = self.timestamps.validate(transcript)
        transcript = self.speakers.annotate(transcript)
        self._save(job_id, transcript)
        return transcript

    def load(self, job_id: str) -> Transcript | None:
        path = self.paths.transcript_path(job_id)
        if not path.is_file():
            return None
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
            segments = tuple(
                TranscriptSegment(
                    start=float(segment["start"]),
                    end=float(segment["end"]),
                    text=str(segment["text"]),
                    words=tuple(
                        WordTimestamp(
                            start=float(word["start"]),
                            end=float(word["end"]),
                            text=str(word["text"]),
                            probability=word.get("probability"),
                        )
                        for word in segment["words"]
                    ),
                    average_log_probability=segment.get("average_log_probability"),
                    no_speech_probability=segment.get("no_speech_probability"),
                )
                for segment in value["segments"]
            )
            return Transcript(
                language=str(value["language"]),
                language_probability=value.get("language_probability"),
                segments=segments,
            )
        except (KeyError, TypeError, ValueError, json.JSONDecodeError):
            return None

    def _save(self, job_id: str, transcript: Transcript) -> None:
        path = self.paths.transcript_path(job_id)
        path.write_text(json.dumps(transcript.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
