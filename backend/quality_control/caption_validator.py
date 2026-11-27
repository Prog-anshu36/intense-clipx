"""Validate the generated ASS caption artifact used for burned subtitles."""

from pathlib import Path


class CaptionValidator:
    def validate(self, caption_path: Path | None, duration_seconds: float = 50.0) -> bool:
        if caption_path is None or not caption_path.is_file() or caption_path.stat().st_size == 0:
            return False
        try:
            text = caption_path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            return False
        if "[Events]" not in text or "[V4+ Styles]" not in text:
            return False
        dialogues = [line for line in text.splitlines() if line.startswith("Dialogue:")]
        if not dialogues:
            return False
        previous_start = -1.0
        for line in dialogues:
            fields = line.split(",", maxsplit=9)
            if len(fields) != 10 or not fields[9].strip():
                return False
            try:
                start = self._seconds(fields[1])
                end = self._seconds(fields[2])
            except (TypeError, ValueError):
                return False
            if start < previous_start or start < 0 or end <= start or end > duration_seconds + 0.1:
                return False
            previous_start = start
        return True

    @staticmethod
    def _seconds(value: str) -> float:
        hours, minutes, seconds = value.strip().split(":")
        return float(hours) * 3600 + float(minutes) * 60 + float(seconds)
