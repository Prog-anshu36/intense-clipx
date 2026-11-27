"""Caption style defaults for mobile-safe, high-contrast subtitles."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CaptionPreset:
    font_name: str = "Arial"
    font_size: int = 58
    primary_colour: str = "&H00FFFFFF"
    highlight_colour: str = "&H0000FFFF"
    outline_colour: str = "&H00000000"
    margin_vertical: int = 330
    maximum_words: int = 7


DEFAULT_CAPTION_PRESET = CaptionPreset()
