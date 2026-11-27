# Dependency plan

## Phase 1 installed dependencies

- FastAPI and Uvicorn: HTTP service and local server.
- Pydantic Settings: validated environment configuration.
- Pytest and HTTPX: API verification.
- Ruff: static linting.

## Deferred dependencies

- FFmpeg/FFprobe: FFmpeg 9.1 and FFprobe 9.1 are installed via WinGet and verified. The project-local `imageio-ffmpeg` package is an FFmpeg fallback; FFprobe remains system-provided.
- OpenCV and PySceneDetect: added in Phase 3 for CPU-based visual metadata, bounded frame sampling, and scene-boundary detection.
- faster-whisper: add in Phase 4, pin only after CPU benchmark testing.
- Celery and Redis: add in Phase 11 unless measured workload requires earlier durable workers.
- PostgreSQL: introduce with the first persistent multi-job requirements; do not add Supabase simultaneously.
- React, Vite, Tailwind: frontend package dependencies are installed independently in `frontend/`.

This staged plan prevents unnecessary model downloads, RAM use, and installation conflicts on the current PC.
