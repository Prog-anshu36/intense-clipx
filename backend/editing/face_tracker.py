"""Lightweight CPU face sampling for stable horizontal framing."""

from pathlib import Path
from statistics import median

import cv2


class FaceTracker:
    def __init__(self, samples: int = 8) -> None:
        self.samples = samples
        cascade_path = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
        self.detector = cv2.CascadeClassifier(str(cascade_path))

    def horizontal_focus(self, source: Path, start_seconds: float, duration_seconds: float = 50.0) -> float:
        capture = cv2.VideoCapture(str(source))
        centers: list[float] = []
        try:
            for index in range(self.samples):
                offset = duration_seconds * index / max(self.samples - 1, 1)
                capture.set(cv2.CAP_PROP_POS_MSEC, (start_seconds + offset) * 1000)
                success, frame = capture.read()
                if not success or frame is None or frame.shape[1] <= 0:
                    continue
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.detector.detectMultiScale(gray, scaleFactor=1.15, minNeighbors=5, minSize=(40, 40))
                if len(faces):
                    x, _, width, _ = max(faces, key=lambda face: int(face[2]) * int(face[3]))
                    centers.append((float(x) + float(width) / 2) / frame.shape[1])
        finally:
            capture.release()
        return median(centers) if centers else 0.5
