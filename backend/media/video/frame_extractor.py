"""Extract a bounded number of representative JPEG frames."""

from pathlib import Path

import cv2

from backend.core.exceptions import MediaProcessingError
from backend.media.video.video_analyzer import VideoAnalyzer


class FrameExtractor:
    def __init__(self, analyzer: VideoAnalyzer | None = None) -> None:
        self.analyzer = analyzer or VideoAnalyzer()

    def extract(self, source: Path, destination: Path, max_frames: int = 24) -> list[Path]:
        analysis = self.analyzer.analyze(source)
        destination.mkdir(parents=True, exist_ok=True)
        sample_count = min(max_frames, max(1, int(analysis.duration_seconds) + 1))
        target_frames = sorted({round(index * (analysis.frame_count - 1) / max(sample_count - 1, 1)) for index in range(sample_count)})
        capture = cv2.VideoCapture(str(source))
        paths: list[Path] = []
        try:
            for sequence, frame_index in enumerate(target_frames):
                capture.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
                ok, frame = capture.read()
                output = destination / f"frame_{sequence:04d}_{frame_index:08d}.jpg"
                if not ok or not cv2.imwrite(str(output), frame):
                    raise MediaProcessingError("Frame extraction failed.")
                paths.append(output)
        finally:
            capture.release()
        return paths
