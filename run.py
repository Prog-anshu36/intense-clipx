"""One-command local launcher for INTENSITY CLIPPER."""

import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

import uvicorn

from backend.config import get_settings

PROJECT_ROOT = Path(__file__).resolve().parent
FRONTEND_ROOT = PROJECT_ROOT / "frontend"
FRONTEND_DIST = FRONTEND_ROOT / "dist" / "index.html"


def npm_command() -> str:
    """Find npm even when Windows launches this app without the VS Code PATH."""
    discovered = shutil.which("npm.cmd") or shutil.which("npm")
    if discovered:
        return discovered
    windows_default = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "nodejs" / "npm.cmd"
    if windows_default.is_file():
        return str(windows_default)
    raise FileNotFoundError("npm was not found. Install Node.js 20 or later.")


def ensure_browser_app() -> None:
    """Install frontend packages once and compile the browser interface."""
    npm = npm_command()
    if not (FRONTEND_ROOT / "node_modules").is_dir():
        print("Installing browser interface dependencies (first run only)...")
        subprocess.run([npm, "install"], cwd=FRONTEND_ROOT, check=True)
    print("Preparing the browser interface...")
    subprocess.run([npm, "run", "build"], cwd=FRONTEND_ROOT, check=True)
    if not FRONTEND_DIST.is_file():
        raise RuntimeError("The browser interface could not be built.")


def open_browser_when_ready(url: str) -> None:
    """Avoid opening a browser tab before Uvicorn has started listening."""
    health_url = f"{url}/api/v1/health"
    for _ in range(80):
        try:
            with urllib.request.urlopen(health_url, timeout=0.5) as response:
                if response.status == 200:
                    webbrowser.open(url, new=2)
                    return
        except (urllib.error.URLError, TimeoutError):
            time.sleep(0.25)
    print(f"Server is still starting. Open {url} in your browser in a moment.")


def available_port(host: str, preferred_port: int) -> int:
    """Use the usual port, or the next free local port if an old app owns it."""
    for port in range(preferred_port, preferred_port + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            try:
                probe.bind((host, port))
                return port
            except OSError:
                continue
    raise RuntimeError(f"No free local port was found from {preferred_port} to {preferred_port + 19}.")


if __name__ == "__main__":
    settings = get_settings()
    try:
        ensure_browser_app()
    except (FileNotFoundError, subprocess.CalledProcessError) as error:
        print(f"Could not prepare the browser interface: {error}", file=sys.stderr)
        raise SystemExit(1) from error
    port = available_port(settings.api_host, settings.api_port)
    url = f"http://{settings.api_host}:{port}"
    if port != settings.api_port:
        print(f"Port {settings.api_port} is already in use; using {port} instead.")
    print(f"Opening INTENSITY CLIPPER at {url}")
    threading.Thread(target=open_browser_when_ready, args=(url,), daemon=True).start()
    # Reload starts a separate watcher/child-process pair, which can orphan
    # in-process workers on Windows.  Keep the local processing host single
    # process; restart it normally after code changes.
    uvicorn.run("backend.main:app", host=settings.api_host, port=port, reload=False)
