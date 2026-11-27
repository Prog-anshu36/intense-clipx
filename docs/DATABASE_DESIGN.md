# Database design

Local V1 uses SQLite at storage/intensity_clipper.db. The jobs table stores the source path, durable status, active stage, real progress value, error, and timestamps. The clips table stores approved or reviewed clip paths, original timestamps, viral score, quality score, and status.

Repository boundaries isolate SQL so PostgreSQL can replace SQLite later without changing processing modules.
