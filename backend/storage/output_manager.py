"""Atomic promotion of validated clips into approved storage."""

import shutil
from pathlib import Path


class OutputManager:
    def promote(self, source: Path, approved_directory: Path) -> Path:
        if not source.is_file():
            raise FileNotFoundError(source)
        approved_directory.mkdir(parents=True, exist_ok=True)
        destination = approved_directory / source.name
        temporary = destination.with_suffix(destination.suffix + ".saving")
        shutil.copy2(source, temporary)
        temporary.replace(destination)
        return destination
