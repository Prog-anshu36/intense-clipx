"""Split transcripts at segment boundaries with deliberate context overlap."""

from dataclasses import dataclass

from backend.transcription.transcript_formatter import Transcript


@dataclass(frozen=True)
class TranscriptChunk:
    index: int
    start_seconds: float
    end_seconds: float
    text: str


class TranscriptChunker:
    def __init__(self, max_characters: int, overlap_segments: int) -> None:
        self.max_characters = max_characters
        self.overlap_segments = overlap_segments

    def chunk(self, transcript: Transcript) -> list[TranscriptChunk]:
        segments = transcript.segments
        if not segments:
            return []
        chunks: list[TranscriptChunk] = []
        start_index = 0
        while start_index < len(segments):
            end_index = start_index
            text_parts: list[str] = []
            while end_index < len(segments):
                candidate = self._format_segment(segments[end_index].start, segments[end_index].end, segments[end_index].text)
                if text_parts and len("\n".join(text_parts)) + len(candidate) + 1 > self.max_characters:
                    break
                text_parts.append(candidate)
                end_index += 1
            if end_index == start_index:
                text_parts.append(segments[end_index].text[: self.max_characters])
                end_index += 1
            chunks.append(TranscriptChunk(len(chunks), segments[start_index].start, segments[end_index - 1].end, "\n".join(text_parts)))
            if end_index == len(segments):
                break
            start_index = max(start_index + 1, end_index - self.overlap_segments)
        return chunks

    @staticmethod
    def _format_segment(start: float, end: float, text: str) -> str:
        return f"[{start:.3f}-{end:.3f}] {text}"
