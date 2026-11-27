"""Resource information used by environment checks and diagnostics."""

import os
import shutil
from pathlib import Path


def cpu_count() -> int:
    return os.cpu_count() or 1


def available_disk_bytes(path: Path) -> int:
    return shutil.disk_usage(path.resolve()).free
