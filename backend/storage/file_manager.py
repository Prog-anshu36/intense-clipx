"""Small filesystem operations kept separate from upload policy."""

from pathlib import Path


class FileManager:
    @staticmethod
    def move(source: Path, destination: Path) -> None:
        destination.parent.mkdir(parents=True, exist_ok=True)
        source.replace(destination)

    @staticmethod
    def remove_if_exists(path: Path) -> None:
        if path.exists():
            path.unlink()
