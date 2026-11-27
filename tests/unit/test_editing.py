import json
import subprocess

import imageio_ffmpeg
import pytest

from backend.editing.editing_presets import get_preset
from backend.editing.effects_adapter import EffectInstruction, EffectsAdapter
from backend.editing.video_renderer import VideoRenderer
from backend.media.ffmpeg.ffmpeg_runner import FFmpegRunner
from backend.media.video.video_analyzer import VideoAnalyzer


def test_clean_podcast_is_effect_free_by_default():
    assert get_preset().allow_optional_effects is False
    assert get_preset("dynamic_podcast").allow_optional_effects is True


def test_effect_adapter_writes_a_bounded_plan(tmp_path):
    plan = EffectsAdapter().write_plan(
        [EffectInstruction("lean-in", 2, 4, {"zoom": "1.2"})],
        tmp_path / "effects.json",
    )

    assert json.loads(plan.read_text())["effects"][0]["fx"] == "lean-in"


def test_effect_adapter_rejects_unapproved_or_long_effects(tmp_path):
    with pytest.raises(ValueError):
        EffectsAdapter().write_plan([EffectInstruction("rabbit-hole", 0, 2, {})], tmp_path / "bad.json")
    with pytest.raises(ValueError):
        EffectsAdapter().write_plan([EffectInstruction("lean-in", 0, 5, {})], tmp_path / "long.json")


def test_clean_renderer_creates_vertical_h264_mp4(tmp_path):
    source = tmp_path / "source.mp4"
    output = tmp_path / "vertical.mp4"
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-y",
            "-f", "lavfi", "-i", "color=c=blue:s=320x240:r=30:d=1",
            "-f", "lavfi", "-i", "sine=frequency=440:d=1",
            "-c:v", "libx264", "-c:a", "aac", "-shortest", str(source),
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    VideoRenderer(FFmpegRunner(imageio_ffmpeg.get_ffmpeg_exe())).render(source, output, 0, duration_seconds=1)

    analysis = VideoAnalyzer().analyze(output)
    assert (analysis.width, analysis.height) == (1080, 1920)
