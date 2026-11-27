"""Sample frames to detect unintended fully black output."""

from pathlib import Path

import cv2


class BlackFrameDetector:
    def has_unintended_black_frame(self, video_path: Path, samples: int = 8) -> bool:
        capture = cv2.VideoCapture(str(video_path))
        try:
            frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
            if frame_count <= 0:
                return True
            for index in {round(position * (frame_count - 1) / max(samples - 1, 1)) for position in range(samples)}:
                capture.set(cv2.CAP_PROP_POS_FRAMES, index)
                success, frame = capture.read()
                if not success or float(frame.mean()) < 2:
                    return True
            return False
        finally:
            capture.release()
