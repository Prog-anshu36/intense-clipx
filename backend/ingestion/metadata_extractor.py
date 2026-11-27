"""Convert FFprobe data into the stable API metadata contract."""

from backend.api.schemas.upload_schema import VideoMetadata
from backend.core.exceptions import MediaProbeError


class MetadataExtractor:
    def extract(self, probe_data: dict) -> VideoMetadata:
        streams = probe_data.get("streams", [])
        video = next((item for item in streams if item.get("codec_type") == "video"), None)
        audio = next((item for item in streams if item.get("codec_type") == "audio"), None)
        duration = probe_data.get("format", {}).get("duration")
        if not video or not duration:
            raise MediaProbeError("The upload must contain a video stream and duration.")
        try:
            numerator, denominator = video.get("avg_frame_rate", "0/1").split("/")
            frame_rate = float(numerator) / float(denominator)
            return VideoMetadata(
                duration_seconds=float(duration),
                width=int(video["width"]),
                height=int(video["height"]),
                frame_rate=frame_rate,
                video_codec=video["codec_name"],
                audio_codec=audio.get("codec_name") if audio else None,
                has_audio=audio is not None,
                format_name=probe_data["format"]["format_name"],
            )
        except (KeyError, TypeError, ValueError, ZeroDivisionError) as error:
            raise MediaProbeError("The video metadata is incomplete or invalid.") from error
