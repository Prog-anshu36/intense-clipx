"""Editing presets; clean podcast remains the safe default."""

from dataclasses import dataclass


@dataclass(frozen=True)
class EditingPreset:
    name: str
    zoom_factor: float
    allow_optional_effects: bool


CLEAN_PODCAST = EditingPreset("clean_podcast", 1.0, False)
DYNAMIC_PODCAST = EditingPreset("dynamic_podcast", 1.08, True)
CINEMATIC_PODCAST = EditingPreset("cinematic_podcast", 1.04, True)


def get_preset(name: str = "clean_podcast") -> EditingPreset:
    presets = {preset.name: preset for preset in (CLEAN_PODCAST, DYNAMIC_PODCAST, CINEMATIC_PODCAST)}
    if name not in presets:
        raise ValueError(f"Unknown editing preset: {name}.")
    return presets[name]
