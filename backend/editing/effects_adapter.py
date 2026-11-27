"""Adapter for the vendored MIT-licensed visual effects renderer."""

import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from backend.core.exceptions import MediaProcessingError

VENDOR_ROOT = Path(__file__).parent / "effects_vendor"
SCRIPT_PATH = VENDOR_ROOT / "scripts" / "fx.py"
OPTIONAL_EFFECTS = frozenset(
    {"lean-in", "slow-push", "spotlight", "headline-box", "backdrop-word", "timeline"}
)


@dataclass(frozen=True)
class EffectInstruction:
    effect: str
    start_seconds: float
    end_seconds: float
    options: dict[str, str]

    def validate(self) -> None:
        if self.effect not in OPTIONAL_EFFECTS:
            raise ValueError(f"Unsupported optional effect: {self.effect}.")
        if not 0 <= self.start_seconds < self.end_seconds:
            raise ValueError("Effect timing is invalid.")
        if self.end_seconds - self.start_seconds > 4:
            raise ValueError("Optional effects are limited to four seconds.")


class EffectsAdapter:
    def write_plan(self, instructions: list[EffectInstruction], plan_path: Path) -> Path:
        for instruction in instructions:
            instruction.validate()
        plan = {
            "effects": [
                {
                    "fx": item.effect,
                    "start": item.start_seconds,
                    "end": item.end_seconds,
                    **item.options,
                }
                for item in instructions
            ]
        }
        plan_path.write_text(json.dumps(plan), encoding="utf-8")
        return plan_path

    def render(self, source: Path, destination: Path, plan_path: Path) -> Path:
        if not SCRIPT_PATH.is_file():
            raise MediaProcessingError("The vendored effects renderer is unavailable.")
        try:
            subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--plan", str(plan_path), str(source), str(destination)],
                check=True,
                capture_output=True,
                text=True,
                timeout=1800,
            )
        except (OSError, subprocess.SubprocessError) as error:
            raise MediaProcessingError("Optional visual-effects rendering failed.") from error
        return destination
