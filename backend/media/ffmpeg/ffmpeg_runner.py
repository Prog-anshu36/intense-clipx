"""Safe argument-based FFmpeg execution."""

import subprocess

from backend.core.exceptions import MediaProcessingError
from backend.media.ffmpeg.ffmpeg_utils import resolve_ffmpeg


class FFmpegRunner:
    def __init__(self, executable: str) -> None:
        self.executable = executable

    def run(self, arguments: list[str], timeout_seconds: int = 600) -> None:
        try:
            subprocess.run(
                [resolve_ffmpeg(self.executable), "-hide_banner", "-y", *arguments],
                check=True,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
            )
        except (OSError, subprocess.SubprocessError) as error:
            raise MediaProcessingError("FFmpeg could not complete the requested media operation.") from error

    def run_with_diagnostics(self, arguments: list[str], timeout_seconds: int = 600) -> str:
        try:
            result = subprocess.run(
                [resolve_ffmpeg(self.executable), "-hide_banner", "-y", *arguments],
                check=True,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
            )
            return result.stderr
        except (OSError, subprocess.SubprocessError) as error:
            raise MediaProcessingError("FFmpeg could not complete the requested media operation.") from error
