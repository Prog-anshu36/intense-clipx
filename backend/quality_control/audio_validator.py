"""Require a playable AAC audio stream for approved clips."""


class AudioValidator:
    def check(self, has_audio: bool, audio_codec: str | None) -> bool:
        return has_audio and audio_codec == "aac"
