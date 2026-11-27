# API documentation

## `POST /api/v1/uploads`

Accepts one multipart field named `video`. Allowed filename extensions are MP4, MOV, MKV, and WEBM. The server streams the request to temporary local storage, enforces the configured byte limit, then uses FFprobe to confirm stream metadata before preserving the original.

Returns `201 Created` with a generated `job_id`, safe stored filename, byte size, duration, dimensions, frame rate, codecs, format name, and audio presence. Invalid extensions, empty/oversized files, no-audio videos, or unreadable media return `422`.

This endpoint only ingests and validates. It does not start processing, edit media, or fabricate job progress.

## Processing

POST /api/v1/processing/{job_id}/start queues a durable uploaded job. GET /api/v1/processing/{job_id} returns its persisted status, actual stage, progress, and failure reason.

## Clips

GET /api/v1/clips/jobs/{job_id} returns approved clip metadata ordered by viral score.

GET /api/v1/clips/{clip_id}/download securely streams an approved MP4. Local filesystem paths are never exposed by the public clip schema.
