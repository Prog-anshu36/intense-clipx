"""Identify silent ranges using FFmpeg's silencedetect filter."""

import re
from dataclasses import dataclass
from pathlib import Path

from backend.media.ffmpeg.ffmpeg_runner import FFmpegRunner

_SILENCE_START = re.compile(r"silence_start: ([0-9.]+)")
_SILENCE_END = re.compile(r"silence_end: ([0-9.]+)")


@dataclass(frozen=True)
class SilenceRange:
    start_seconds: float
    end_seconds: float


class SilenceDetector:
    def __init__(self, ffmpeg: FFmpegRunner) -> None:
        self.ffmpeg = ffmpeg

    def detect(self, source: Path, noise_db: int = -35, minimum_duration: float = 0.5) -> list[SilenceRange]:
        output = self.ffmpeg.run_with_diagnostics([
            "-i", str(source), "-af", f"silencedetect=noise={noise_db}dB:d={minimum_duration}", "-f", "null", "-",
        ])
        starts = [float(value) for value in _SILENCE_START.findall(output)]
        ends = [float(value) for value in _SILENCE_END.findall(output)]
        return [SilenceRange(start, end) for start, end in zip(starts, ends, strict=False) if end >= start]
