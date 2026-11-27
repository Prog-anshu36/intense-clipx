"""Safe temporary artifact allocation inside project storage."""

from pathlib import Path
from uuid import uuid4


class TemporaryManager:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def allocate(self, suffix: str = "") -> Path:
        if suffix and not suffix.startswith("."):
            suffix = f".{suffix}"
        return self.root / f"{uuid4()}{suffix}"

    def remove(self, path: Path) -> None:
        target = path.resolve()
        if self.root not in target.parents:
            raise ValueError("Temporary path is outside the configured root.")
        if target.is_file():
            target.unlink()
