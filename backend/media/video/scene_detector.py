"""Detect content-based scene boundaries with PySceneDetect."""

from dataclasses import dataclass
from pathlib import Path

from scenedetect import ContentDetector, detect

from backend.media.video.video_analyzer import VideoAnalyzer


@dataclass(frozen=True)
class Scene:
    start_seconds: float
    end_seconds: float


class SceneDetector:
    def detect(self, source: Path, threshold: float = 27.0) -> list[Scene]:
        boundaries = detect(str(source), ContentDetector(threshold=threshold))
        if not boundaries:
            duration = VideoAnalyzer().analyze(source).duration_seconds
            return [Scene(0.0, duration)]
        return [Scene(start.get_seconds(), end.get_seconds()) for start, end in boundaries]
