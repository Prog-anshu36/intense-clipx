"""Burn ASS subtitles into an MP4 through FFmpeg/libass."""

from pathlib import Path

from backend.media.ffmpeg.ffmpeg_runner import FFmpegRunner


class SubtitleRenderer:
    def __init__(self, ffmpeg: FFmpegRunner) -> None:
        self.ffmpeg = ffmpeg

    def render(self, source: Path, subtitle_path: Path, destination: Path) -> Path:
        safe_subtitle_path = subtitle_path.resolve().as_posix().replace(":", "\\:").replace("'", "\\'")
        destination.parent.mkdir(parents=True, exist_ok=True)
        self.ffmpeg.run([
            "-i", str(source), "-vf", f"subtitles=filename='{safe_subtitle_path}'",
            "-c:v", "libx264", "-c:a", "copy", "-movflags", "+faststart", str(destination),
        ])
        return destination
