"""Coordinate the clean base render and explicitly selected optional effects."""

from pathlib import Path

from backend.editing.editing_presets import get_preset
from backend.editing.effects_adapter import EffectInstruction, EffectsAdapter
from backend.editing.video_renderer import VideoRenderer


class EditingService:
    def __init__(self, renderer: VideoRenderer, effects: EffectsAdapter | None = None) -> None:
        self.renderer = renderer
        self.effects = effects or EffectsAdapter()

    def edit(
        self,
        source: Path,
        destination: Path,
        start_seconds: float,
        preset_name: str = "clean_podcast",
        effects: list[EffectInstruction] | None = None,
    ) -> Path:
        preset = get_preset(preset_name)
        base_output = self.renderer.render(source, destination, start_seconds)
        if not effects:
            return base_output
        if not preset.allow_optional_effects:
            raise ValueError("The clean podcast preset does not permit optional visual effects.")
        plan_path = destination.with_suffix(".effects.json")
        self.effects.write_plan(effects, plan_path)
        return self.effects.render(base_output, destination.with_name(f"{destination.stem}_effects.mp4"), plan_path)
