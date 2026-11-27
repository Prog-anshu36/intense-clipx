# Architecture

INTENSITY CLIPPER is a local-first modular monolith at launch: a React/Vite client communicates with a FastAPI API, which creates and tracks durable processing jobs. Long-running work stays outside request handlers and will move through explicit pipeline stages. Local filesystem storage is used first; storage access is isolated so object storage can replace it later.

## Approved boundaries

| Boundary | Owns | Must not own |
|---|---|---|
| API | request validation, response contracts | media or AI business logic |
| Ingestion | safe upload persistence, probes, metadata | transcription and rendering |
| Media | FFmpeg/OpenCV/PySceneDetect adapters | candidate decisions |
| Transcription | timestamped immutable transcript | captions visual styling |
| Intelligence | chunked semantic understanding | fixed clip boundaries |
| Viral detection | scored, explainable moment candidates | final export |
| Clip selection | exactly-50-second non-overlapping selections | pixels/audio rendering |
| Editing/captions | output rendering from approved selection | selection scoring |
| Quality control | mandatory checks and bounded correction requests | silently approving failures |
| Orchestration | stage transitions, retries, progress, cleanup | domain analysis internals |

## Decisions and constraints

- Python 3.11 is the baseline. Python 3.13 is not the initial target because several planned AI/video libraries may lack stable wheels.
- FFmpeg/FFprobe are mandatory external dependencies from Phase 2.
- The GT 730 is treated as non-accelerating; transcription and analysis must have CPU paths, bounded concurrency, and disk-based intermediates.
- A 50-second clip is a hard output invariant. Candidate windows are evaluated before rendering, not repaired by arbitrary trimming afterwards.
- AI scores rank candidates; mandatory technical validation is authoritative for delivery.
- SQLite is suitable for the local foundation job metadata store if needed before PostgreSQL; the database boundary keeps that choice replaceable. PostgreSQL/Redis/Celery are deferred until background workload requirements are implemented and measured.
