"""Render a clean, vertical, fixed-duration MP4 clip using FFmpeg."""

from pathlib import Path

from backend.editing.audio_enhancer import AudioEnhancer
from backend.editing.crop_engine import CropEngine
from backend.editing.face_tracker import FaceTracker
from backend.media.ffmpeg.ffmpeg_runner import FFmpegRunner


class VideoRenderer:
    def __init__(self, ffmpeg: FFmpegRunner, preset: str = "veryfast", crf: int = 20) -> None:
        self.ffmpeg = ffmpeg
        self.crop = CropEngine()
        self.audio = AudioEnhancer()
        self.faces = FaceTracker()
        self.preset = preset
        self.crf = crf

    def render(
        self,
        source: Path,
        destination: Path,
        start_seconds: float,
        duration_seconds: float = 50.0,
        caption_path: Path | None = None,
    ) -> Path:
        destination.parent.mkdir(parents=True, exist_ok=True)
        focus = self.faces.horizontal_focus(source, start_seconds, duration_seconds)
        video_filters = [self.crop.default_filter(focus)]
        if caption_path is not None:
            safe_caption = caption_path.resolve().as_posix().replace(":", "\\:").replace("'", "\\'")
            video_filters.append(f"subtitles=filename='{safe_caption}'")
        self.ffmpeg.run([
            "-ss", f"{start_seconds:.3f}", "-i", str(source), "-t", f"{duration_seconds:.3f}",
            "-vf", ",".join(video_filters), "-af", self.audio.filter_expression(),
            "-r", "30", "-c:v", "libx264", "-preset", self.preset, "-crf", str(self.crf),
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart", str(destination),
        ])
        return destination
