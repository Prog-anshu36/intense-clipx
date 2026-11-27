"""Resolve installed FFmpeg executables without using a shell."""

import os
import shutil
from pathlib import Path

from backend.core.exceptions import MediaProcessingError


def resolve_ffmpeg(executable: str) -> str:
    if Path(executable).is_file() or shutil.which(executable):
        return executable
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        matches = list(
            (Path(local_app_data) / "Microsoft" / "WinGet" / "Packages").glob(
                "Gyan.FFmpeg*/**/ffmpeg.exe"
            )
        )
        if matches:
            return str(matches[0])
    raise MediaProcessingError("FFmpeg is unavailable. Install it and configure FFMPEG_PATH.")
