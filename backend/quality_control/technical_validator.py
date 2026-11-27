"""Independent mandatory technical quality checks using FFprobe and OpenCV."""

from dataclasses import dataclass
from pathlib import Path

from backend.ingestion.video_probe import VideoProbe
from backend.quality_control.audio_validator import AudioValidator
from backend.quality_control.black_frame_detector import BlackFrameDetector
from backend.quality_control.caption_validator import CaptionValidator
from backend.quality_control.duration_checker import DurationChecker
from backend.quality_control.resolution_checker import ResolutionChecker


@dataclass(frozen=True)
class TechnicalReport:
    passed: bool
    checks: dict[str, bool]


class TechnicalValidator:
    def __init__(self, probe: VideoProbe) -> None:
        self.probe = probe
        self.duration = DurationChecker()
        self.resolution = ResolutionChecker()
        self.audio = AudioValidator()
        self.black_frames = BlackFrameDetector()
        self.captions = CaptionValidator()

    def validate(self, video_path: Path, caption_path: Path | None) -> TechnicalReport:
        data = self.probe.probe(video_path)
        streams = data["streams"]
        video = next((stream for stream in streams if stream.get("codec_type") == "video"), {})
        audio = next((stream for stream in streams if stream.get("codec_type") == "audio"), None)
        checks = {
            "duration": self.duration.check(float(data["format"]["duration"])),
            "resolution": self.resolution.check(int(video.get("width", 0)), int(video.get("height", 0))),
            "mp4_container": "mp4" in data["format"].get("format_name", ""),
            "h264_video": video.get("codec_name") == "h264",
            "aac_audio": self.audio.check(audio is not None, audio.get("codec_name") if audio else None),
            "captions_present": self.captions.validate(caption_path),
            "black_frames": not self.black_frames.has_unintended_black_frame(video_path),
        }
        return TechnicalReport(all(checks.values()), checks)
