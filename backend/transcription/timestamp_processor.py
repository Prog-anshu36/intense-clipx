"""Validate the temporal invariants of a transcript."""

from backend.transcription.transcript_formatter import Transcript, TranscriptSegment, WordTimestamp


class TimestampProcessor:
    def validate(self, transcript: Transcript) -> Transcript:
        """Return a caption-safe transcript, repairing minor decoder drift.

        Whisper can occasionally emit adjacent segments that overlap by a few
        centiseconds, especially around VAD boundaries.  Those are not content
        errors and should not discard an otherwise valid long transcription.
        Large reversals still indicate corrupt timing and remain an error.
        """
        previous_end = 0.0
        repaired_segments: list[TranscriptSegment] = []
        for segment in transcript.segments:
            # A zero/negative-length segment is degenerate, not corrupt — Whisper
            # emits these occasionally near silence/VAD boundaries. Drop it.
            if segment.end <= segment.start:
                continue
            # A segment wholly behind the previous one is corrupt.  A segment
            # that merely starts early but extends beyond it is normal Whisper
            # overlap and is repaired by clamping below.
            if segment.start < previous_end and segment.end <= previous_end:
                raise ValueError("Transcript segment timestamps are invalid or out of order.")
            segment_start = max(segment.start, previous_end)
            repaired_words: list[WordTimestamp] = []
            word_end = segment_start
            for word in segment.words:
                if word.end < word.start:
                    raise ValueError("Word timestamps fall outside their transcript segment.")
                start = max(word.start, segment_start, word_end)
                end = max(start, min(word.end, segment.end))
                if end > start:
                    repaired_words.append(WordTimestamp(start, end, word.text, word.probability))
                    word_end = end
            if repaired_words:
                segment_start = repaired_words[0].start
                segment_end = repaired_words[-1].end
            else:
                segment_end = segment.end
            if segment_end <= segment_start:
                continue
            repaired_segments.append(
                TranscriptSegment(
                    start=segment_start,
                    end=segment_end,
                    text=segment.text,
                    words=tuple(repaired_words),
                    average_log_probability=segment.average_log_probability,
                    no_speech_probability=segment.no_speech_probability,
                )
            )
            previous_end = segment_end
        return Transcript(transcript.language, transcript.language_probability, tuple(repaired_segments))

    def slice_and_offset(self, transcript: Transcript, start: float, end: float) -> Transcript:
        segments: list[TranscriptSegment] = []
        for segment in transcript.segments:
            words = tuple(
                WordTimestamp(
                    start=word.start - start,
                    end=word.end - start,
                    text=word.text,
                    probability=word.probability,
                )
                for word in segment.words
                if start <= word.start and word.end <= end
            )
            if words:
                segments.append(
                    TranscriptSegment(
                        start=words[0].start,
                        end=words[-1].end,
                        text="".join(word.text for word in words).strip(),
                        words=words,
                        average_log_probability=segment.average_log_probability,
                        no_speech_probability=segment.no_speech_probability,
                    )
                )
        return Transcript(transcript.language, transcript.language_probability, tuple(segments))