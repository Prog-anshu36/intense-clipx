"""Report the foundation prerequisites without mutating the machine."""

import shutil
import sys


def main() -> int:
    python_supported = (3, 11) <= sys.version_info[:2] < (3, 13)
    print(f"Python: {sys.version.split()[0]} ({'supported' if python_supported else 'use Python 3.11'})")
    for executable in ("ffmpeg", "ffprobe"):
        state = shutil.which(executable) or "not found"
        print(f"{executable}: {state}")
    return 0 if python_supported and all(shutil.which(item) for item in ("ffmpeg", "ffprobe")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
