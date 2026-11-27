# Development log

## Current phase

Phase 12 — Final Testing and Optimization

## Completed

- Approved modular boundaries and CPU-first operating constraints.
- Created the repository layout and local storage boundaries.
- Added FastAPI foundation, typed settings, central logging, versioned health endpoint, and its automated test.
- Added React/Vite interface shell.
- Added dependency/environment documentation and verification script.
- Implemented Phase 2 upload API and browser upload interface.
- Implemented streamed local upload persistence, safe filenames and paths, configurable limits, FFprobe inspection, and structured metadata responses.
- Added Phase 2 unit and API rejection tests.
- Implemented Phase 3 FFmpeg audio extraction/conversion, silence detection, OpenCV metadata/frame sampling, and PySceneDetect scene-boundary detection.
- Added a real-media integration test generated from a small synthetic video.
- Added CPU-first lazy faster-whisper integration, structured timestamped transcript persistence, language reporting, timestamp validation, and word-timing availability checks.
- Explicitly retained speaker diarisation as unavailable rather than producing fabricated speaker labels.
- Added configuration and a real LM Studio-compatible structured LLM client, transcript chunking with overlap, context propagation, topic/content/story/emotion analyzers, and global summary contracts.
- Added evidence-based hook, emotion, story, educational, curiosity, and context detectors; configurable weighted scoring; and timestamp-bounded candidate generation.
- Added exact 50-second window generation, boundary shifting to nearby transcript boundaries, standalone-context gates, overlap removal, and ranking.
- Added FFmpeg clean vertical rendering, 30 FPS H.264/AAC output, loudness normalization, preset controls, and an optional adapter for the user-supplied Effects-v1 renderer.
- Vendored the MIT-licensed effects package with its licence and third-party notices preserved; optional effects are restricted to brief, approved effects and excluded from the default preset.
- Added word-timestamp-based ASS karaoke caption generation, yellow word highlighting, high-contrast two-line-safe grouping, and FFmpeg subtitle burn-in.
- Added independent FFprobe/OpenCV technical validation, structured content review, mandatory approval gates, transparent quality scoring, and a bounded two-attempt correction policy.
- Added SQLite job/clip persistence, real stage progress, a single-worker background task manager, processing/status/clip APIs, bounded retries, safe cleanup primitives, and the concrete upload-to-QC pipeline.
- Added clip-relative transcript timing so captions synchronize correctly within each 50-second export.
- Added secure approved-clip streaming, results retrieval, video previews, score presentation, and individual downloads without exposing local filesystem paths.
- Installed and verified the faster-whisper `base` model with CPU `int8` inference; a real generated-speech transcription smoke test preserved the expected English text.
- Installed the MediaPipe/OpenCV-contrib effects dependencies and verified the vendored Effects-v1 command-line runtime.
- Installed the LM Studio CPU runtime and the official Qwen2.5 3B Instruct Q4_K_M GGUF model, exposed it through a localhost OpenAI-compatible endpoint, and passed the backend structured-JSON acceptance test.
- Rebuilt local intelligence around a single JSON-Schema-constrained analysis per transcript chunk, multiple timestamped candidates, persistent per-chunk checkpoints, and a bounded deterministic fallback when the CPU model is unavailable or slow.
- Optimized rendering to apply captions during the original vertical render, added CPU-friendly H.264 settings, bounded output to five ranked clips, and added static face-aware framing with a centered fallback.
- Added caption-artifact validation, interrupted-job recovery, ZIP delivery for all approved clips, and a complete light workspace dashboard for uploading, processing progress, previews, scores, and downloads.

## Pending

- Complete the active real-video acceptance run and review generated clips manually.
- Benchmark end-to-end processing time and peak memory on the target PC after the active run.
- Configure Git author identity before creating the first project commit.

## Architectural decisions

- No GPU acceleration is assumed.
- No media processing occurs in HTTP request handlers.
- Original uploads and generated derivatives remain separate.
- Every stage will use explicit typed contracts and retain source artifacts for traceability.
- Uploads are written to a per-job temporary file and moved to `storage/input` only after a successful FFprobe validation.

## Environment verification

- Python 3.11.9 is installed and used by the project virtual environment.
- FFmpeg 9.1 and FFprobe 9.1 are installed via WinGet and verified by direct executable invocation. Restart VS Code after installation if its existing terminal does not yet resolve them through `PATH`.
- The project also has an `imageio-ffmpeg` fallback for FFmpeg; FFprobe should remain the system-provided executable used by media validation.
- faster-whisper `base` is downloaded and verified with CPU `int8` inference.
- MediaPipe 1.2.3 and OpenCV-contrib 5.1.0 are installed and import successfully on Python 3.11.
- The local intelligence endpoint runs Qwen2.5-3B-Instruct Q4_K_M through LM Studio's AVX2 llama.cpp CPU server at `http://127.0.0.1:1234/v1` with the `local-model` alias.
