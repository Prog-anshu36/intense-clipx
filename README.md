# INTENSITY CLIPPER

An autonomous, local-first system for turning user-uploaded long-form videos into quality-controlled, captioned 50-second vertical clips.

## Current status

The local V1 pipeline is implemented: upload, FFmpeg media preparation, faster-whisper transcription, local intelligence analysis, 50-second selection, vertical rendering, animated captions, quality control, preview, and downloads.

## Prerequisites

- Python 3.11 (recommended for the planned media and AI dependencies)
- Node.js 20 or later
- FFmpeg and FFprobe (required from Phase 2 onward)

## Run the local application

For normal use, you need only one VS Code terminal. `run.py` prepares the
browser interface, starts the local server, and opens the app.

```powershell
& 'C:\\Users\\Anshu\\AppData\\Local\\Programs\\Python\\Python311\\python.exe' -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

The application opens at `http://127.0.0.1:8000`. Uploads, processing status,
previews, and downloads all happen in that browser page. Do not close the VS
Code terminal while a job is processing. The first run installs browser
dependencies if needed.

## Frontend development only

```powershell
cd frontend
npm install
npm run dev
```

This is only needed when changing the frontend. Normal use is simply `python run.py`.

## Local performance profile

- The default pipeline uses CPU-only processing and one background worker.
- The local LLM is constrained to JSON Schema output and a 105-second attempt limit. If it is unavailable or slow, the pipeline continues using local transcript heuristics and records its checkpoints.
- Video output is limited to the five highest-ranked clips, rendered directly with captions in one FFmpeg pass using the `veryfast` H.264 preset.
- A completed transcript and intelligence checkpoint are reused when a job is restarted.

See `docs/ARCHITECTURE.md`, `docs/DEVELOPMENT_LOG.md`, and `docs/DEPENDENCY_PLAN.md` for the approved foundation decisions.
