"""Extract transcription-ready WAV audio using FFmpeg."""

from pathlib import Path

from backend.media.ffmpeg.ffmpeg_runner import FFmpegRunner


class AudioExtractor:
    def __init__(self, ffmpeg: FFmpegRunner) -> None:
        self.ffmpeg = ffmpeg

    def extract_for_transcription(self, source: Path, destination: Path) -> Path:
        destination.parent.mkdir(parents=True, exist_ok=True)
        self.ffmpeg.run([
            "-i", str(source), "-map", "0:a:0", "-ac", "1", "-ar", "16000",
            "-c:a", "pcm_s16le", str(destination),
        ])
        return destination
