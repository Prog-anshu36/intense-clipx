# AI pipeline

Phase 4 uses faster-whisper in CPU int8 mode by default. The configured model is lazy-loaded on the first transcription request; this avoids model download and memory allocation during ordinary API startup.

Each transcription retains the detected language and probability, segment timestamps, word timestamps, text, average log probability, and no-speech probability. Timestamp order and word containment are validated before immutable JSON is written to storage/transcripts.

Speaker diarisation is deliberately not represented as complete. Faster-whisper alone does not provide trustworthy speaker identities, so no speaker labels are emitted until a separately evaluated diarisation integration is approved.

Phase 5 adds hierarchical intelligence. Timestamped transcript segments are chunked at natural segment boundaries with overlap; each chunk is analyzed through the configured LM Studio-compatible endpoint and a global summary is generated from those bounded results. The client accepts only valid JSON objects with required fields and raises an explicit failure when the local model is offline or malformed.

Phase 6 evaluates timestamp-labelled chunks for hooks, emotion, storytelling, information value, curiosity, standalone context, and conclusion strength. The configured weights yield a transparent ranking score; they are not a claim or prediction of actual virality.
