import subprocess

import imageio_ffmpeg

from backend.media.audio.audio_extractor import AudioExtractor
from backend.media.audio.silence_detector import SilenceDetector
from backend.media.ffmpeg.ffmpeg_runner import FFmpegRunner
from backend.media.video.frame_extractor import FrameExtractor
from backend.media.video.scene_detector import SceneDetector
from backend.media.video.video_analyzer import VideoAnalyzer
from backend.orchestration.retry_manager import RetryManager
from backend.transcription.timestamp_processor import TimestampProcessor
from backend.transcription.transcript_formatter import Transcript, TranscriptSegment, WordTimestamp


def _make_test_video(path):
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-hide_banner", "-y",
            "-f", "lavfi", "-i", "color=c=black:s=320x240:r=30:d=1",
            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:d=1",
            "-c:v", "libx264", "-c:a", "aac", "-shortest", str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def test_phase_three_media_operations_use_real_video(tmp_path):
    source = tmp_path / "source.mp4"
    audio = tmp_path / "audio.wav"
    frames = tmp_path / "frames"
    _make_test_video(source)

    runner = FFmpegRunner(imageio_ffmpeg.get_ffmpeg_exe())
    analysis = VideoAnalyzer().analyze(source)
    extracted_audio = AudioExtractor(runner).extract_for_transcription(source, audio)
    extracted_frames = FrameExtractor().extract(source, frames, max_frames=3)
    silence_ranges = SilenceDetector(runner).detect(audio)
    scenes = SceneDetector().detect(source)

    assert analysis.width == 320
    assert analysis.height == 240
    assert analysis.frame_rate == 30
    assert extracted_audio.is_file()
    assert len(extracted_frames) == 2
    assert all(frame.is_file() for frame in extracted_frames)
    assert isinstance(silence_ranges, list)
    assert scenes[0].start_seconds == 0


def test_clip_transcript_is_offset_to_zero():
    transcript = Transcript(
        "en",
        1.0,
        (
            TranscriptSegment(
                10,
                12,
                "Hello world",
                (WordTimestamp(10, 11, "Hello"), WordTimestamp(11, 12, " world")),
            ),
        ),
    )

    clipped = TimestampProcessor().slice_and_offset(transcript, 10, 60)

    assert clipped.segments[0].words[0].start == 0
    assert clipped.segments[0].words[-1].end == 2


def test_retry_manager_is_bounded():
    attempts = []

    def operation():
        attempts.append(1)
        if len(attempts) < 2:
            raise RuntimeError("temporary")
        return "ok"

    assert RetryManager().run(operation) == "ok"
    assert len(attempts) == 2
