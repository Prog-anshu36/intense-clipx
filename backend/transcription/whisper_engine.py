"""Lazy CPU-oriented faster-whisper adapter."""

from pathlib import Path

from faster_whisper import WhisperModel

from backend.transcription.transcript_formatter import Transcript, TranscriptSegment, WordTimestamp


class WhisperEngine:
    def __init__(self, model_name: str, compute_type: str = "int8") -> None:
        self.model_name = model_name
        self.compute_type = compute_type
        self._model: WhisperModel | None = None

    @property
    def model(self) -> WhisperModel:
        if self._model is None:
            self._model = WhisperModel(self.model_name, device="cpu", compute_type=self.compute_type)
        return self._model

    def transcribe(self, audio_path: Path, language: str | None = None) -> Transcript:
        segments, info = self.model.transcribe(
            str(audio_path),
            language=language,
            beam_size=5,
            word_timestamps=True,
            vad_filter=True,
        )
        formatted_segments = tuple(
            TranscriptSegment(
                start=float(segment.start),
                end=float(segment.end),
                text=segment.text.strip(),
                words=tuple(
                    WordTimestamp(
                        start=float(word.start),
                        end=float(word.end),
                        text=word.word,
                        probability=float(word.probability) if word.probability is not None else None,
                    )
                    for word in (segment.words or [])
                ),
                average_log_probability=float(segment.avg_logprob),
                no_speech_probability=float(segment.no_speech_prob),
            )
            for segment in segments
        )
        return Transcript(
            language=info.language,
            language_probability=float(info.language_probability),
            segments=formatted_segments,
        )
