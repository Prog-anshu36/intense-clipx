"""Speaker diarisation boundary.

faster-whisper does not perform reliable diarisation by itself. This module
intentionally emits no speaker labels until a separately evaluated diarisation
model is configured.
"""

from backend.transcription.transcript_formatter import Transcript


class SpeakerDetector:
    available = False

    def annotate(self, transcript: Transcript) -> Transcript:
        return transcript
