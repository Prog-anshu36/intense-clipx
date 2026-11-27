# Development and test plan

## Technical decisions and risks

| Decision | Recommendation | Reason |
|---|---|---|
| First-release topology | local modular monolith | Lowest operational complexity while preserving clear module seams |
| Background work | defer Celery/Redis until orchestration (Phase 11) | Avoids running worker infrastructure before real workloads exist |
| Persistence | storage adapter first; SQLite is acceptable locally before PostgreSQL | Keeps early development simple without coupling business logic to a database |
| AI analysis | hierarchical transcript chunks with overlap and structured outputs | Prevents loss of context and avoids multi-hour LLM prompts |
| Visual analysis | sampled frames and scene boundaries, not every frame | Fits the CPU-first hardware constraint |
| GPU | no assumed acceleration | GT 730 is unsuitable for modern model workloads |
| Clip decision | evaluate complete 50-second windows before rendering | Protects narrative coherence and duration invariants |
| Quality gate | technical QC is mandatory and independent of content score | A high semantic score cannot excuse an invalid export |

## Module contracts

All future stage contracts are typed JSON-compatible data and keep an immutable reference to their source artifact.

| Producer | Output | Consumer |
|---|---|---|
| Ingestion | `UploadRecord(job_id, source_path, probe_metadata)` | orchestration, media |
| Audio/video processing | `MediaAnalysis(audio_path, scenes, sampled_frames, metadata)` | transcription, intelligence |
| Transcription | `Transcript(language, segments, words, confidence)` | intelligence, captions |
| Intelligence | `VideoUnderstanding(topics, sections, claims, context)` | viral detection |
| Viral detection | `CandidateMoment(start, end, score_breakdown, rationale)` | clip selection |
| Clip selection | `SelectedClip(exact_start, exact_end, candidate_id)` | editing, captions |
| Editing/captions | `RenderedClip(path, render_metadata)` | quality control |
| Quality control | `QualityReport(scores, failures, status, correction_request)` | orchestration, results |

## Milestones and verification

1. **Phase 1: Foundation** — API shell, configuration, logging, project layout, frontend shell. Verify lint, health test, and frontend build.
2. **Phase 2: Ingestion** — stream uploads, validate/probe media, preserve originals. Test valid, corrupt, oversized, unsupported, and no-audio fixtures.
3. **Phase 3: Audio** — deterministic FFmpeg extraction/conversion and silence analysis. Test duration alignment and missing streams.
4. **Phase 4: Transcription** — CPU benchmark faster-whisper and persist timestamped transcripts. Test English, Hindi, Hinglish, silence, and timestamp ordering.
5. **Phases 5–7: Understanding to selection** — use recorded fixtures and mocked LLM responses to test chunk overlap, structured-output validation, score explainability, exact 50-second windows, and overlap removal.
6. **Phases 8–9: Editing and captions** — render small fixtures; use FFprobe to assert codec, duration, resolution, caption timing, and safe visual layout.
7. **Phase 10: QC** — seed failures for black frames, missing audio, incorrect duration, bad codecs, and captions; assert mandatory failures cannot be approved.
8. **Phase 11: Orchestration** — test idempotency, progress from genuine states, bounded retries, failure recovery, and cleanup.
9. **Phase 12: Acceptance** — test varied containers, resolutions, speakers, accents, long interviews, performance, and human relevance review.

## Integration rule

A later phase may begin only when its unit tests, relevant integration test, lint check, and a representative manual verification pass. No phase may claim performance or caption accuracy targets without measured fixtures and recorded results.
