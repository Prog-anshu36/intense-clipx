"""Safely remove explicitly identified intermediate files only."""

from pathlib import Path


class CleanupManager:
    def remove_intermediates(self, paths: list[Path], allowed_root: Path) -> None:
        root = allowed_root.resolve()
        for path in paths:
            target = path.resolve()
            if root not in target.parents:
                raise ValueError("Refusing to clean a file outside the storage root.")
            if target.is_file():
                target.unlink()
