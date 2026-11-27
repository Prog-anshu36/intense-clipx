"""Convert existing audio to the project canonical analysis format."""

from pathlib import Path

from backend.media.ffmpeg.ffmpeg_runner import FFmpegRunner


class AudioConverter:
    def __init__(self, ffmpeg: FFmpegRunner) -> None:
        self.ffmpeg = ffmpeg

    def to_mono_wav(self, source: Path, destination: Path) -> Path:
        destination.parent.mkdir(parents=True, exist_ok=True)
        self.ffmpeg.run(["-i", str(source), "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(destination)])
        return destination
