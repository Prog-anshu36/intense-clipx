"""Basic audio facts used by later transcription and selection stages."""

from dataclasses import dataclass
from pathlib import Path

from backend.ingestion.video_probe import VideoProbe


@dataclass(frozen=True)
class AudioAnalysis:
    duration_seconds: float
    codec: str
    sample_rate: int | None
    channels: int | None


class AudioAnalyzer:
    def __init__(self, probe: VideoProbe) -> None:
        self.probe = probe

    def analyze(self, source: Path) -> AudioAnalysis:
        data = self.probe.probe(source)
        audio = next((stream for stream in data["streams"] if stream.get("codec_type") == "audio"), None)
        if audio is None:
            raise ValueError("Audio analysis requires an audio stream.")
        return AudioAnalysis(
            duration_seconds=float(data["format"]["duration"]),
            codec=audio["codec_name"],
            sample_rate=int(audio["sample_rate"]) if audio.get("sample_rate") else None,
            channels=int(audio["channels"]) if audio.get("channels") else None,
        )
