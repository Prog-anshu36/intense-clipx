"""Read inexpensive video properties with OpenCV."""

from pathlib import Path

import cv2

from backend.core.exceptions import MediaProcessingError
from backend.media.video.video_metadata import VideoAnalysis


class VideoAnalyzer:
    def analyze(self, source: Path) -> VideoAnalysis:
        capture = cv2.VideoCapture(str(source))
        try:
            if not capture.isOpened():
                raise MediaProcessingError("OpenCV could not open the video.")
            width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            frame_rate = float(capture.get(cv2.CAP_PROP_FPS))
            frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
            if min(width, height, frame_rate, frame_count) <= 0:
                raise MediaProcessingError("The video has incomplete visual metadata.")
            return VideoAnalysis(width, height, frame_rate, frame_count, frame_count / frame_rate)
        finally:
            capture.release()
