"""Download and verify the configured faster-whisper model on explicit request."""

from backend.config import get_settings
from backend.transcription.whisper_engine import WhisperEngine


def main() -> int:
    settings = get_settings()
    engine = WhisperEngine(settings.whisper_model, settings.whisper_compute_type)
    _ = engine.model
    print(f"Downloaded and loaded faster-whisper model: {settings.whisper_model}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
