"""FFprobe adapter for trustworthy media stream inspection."""

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

from backend.core.exceptions import MediaProbeError


class VideoProbe:
    def __init__(self, executable: str) -> None:
        self.executable = executable

    def probe(self, video_path: Path) -> dict[str, Any]:
        command = [
            self._resolve_executable(),
            "-v", "error", "-show_entries",
            "format=format_name,duration:stream=codec_type,codec_name,width,height,avg_frame_rate",
            "-of", "json", str(video_path),
        ]
        try:
            result = subprocess.run(command, check=True, capture_output=True, text=True, timeout=30)
            return json.loads(result.stdout)
        except (OSError, subprocess.SubprocessError, json.JSONDecodeError) as error:
            raise MediaProbeError("The file is not a readable video with valid streams.") from error

    def _resolve_executable(self) -> str:
        if Path(self.executable).is_file() or shutil.which(self.executable):
            return self.executable
        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data:
            matches = list(
                (Path(local_app_data) / "Microsoft" / "WinGet" / "Packages").glob(
                    "Gyan.FFmpeg*/**/ffprobe.exe"
                )
            )
            if matches:
                return str(matches[0])
        raise MediaProbeError("FFprobe is unavailable. Install FFmpeg/FFprobe and configure FFPROBE_PATH.")
