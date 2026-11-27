# Video processing

Phase 3 uses FFmpeg through an argument-based subprocess wrapper—never a shell string—to extract a mono, 16 kHz PCM WAV suitable for transcription and to identify silence ranges. Input media remains unchanged.

OpenCV reads inexpensive visual properties and writes a capped number of representative JPEG frames. PySceneDetect runs content-based scene boundary detection. These operations deliberately avoid per-frame AI inference and respect the CPU-first development environment.

Each operation accepts explicit source and destination paths. Pipeline orchestration, job progress, and retries remain deferred to Phase 11.
