"""Thread-safe repository operations using short SQLite transactions."""

from backend.database.connection import Database
from backend.database.models import ClipRecord, JobRecord


class Repository:
    def __init__(self, database: Database) -> None:
        self.database = database

    def create_job(self, job_id: str, source_path: str) -> None:
        with self.database.connect() as connection:
            connection.execute(
                "INSERT OR REPLACE INTO jobs(job_id,source_path,status,stage,progress,error) VALUES(?,?,?,?,?,NULL)",
                (job_id, source_path, "uploaded", "upload", 0),
            )

    def update_job(self, job_id: str, status: str, stage: str, progress: int, error: str | None = None) -> None:
        with self.database.connect() as connection:
            connection.execute(
                "UPDATE jobs SET status=?,stage=?,progress=?,error=?,updated_at=CURRENT_TIMESTAMP WHERE job_id=?",
                (status, stage, progress, error, job_id),
            )

    def get_job(self, job_id: str) -> JobRecord | None:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT job_id,source_path,status,stage,progress,error,created_at,updated_at FROM jobs WHERE job_id=?",
                (job_id,),
            ).fetchone()
        return JobRecord(**dict(row)) if row else None

    def list_recent_jobs(self, limit: int = 8) -> list[JobRecord]:
        with self.database.connect() as connection:
            rows = connection.execute(
                """SELECT job_id,source_path,status,stage,progress,error,created_at,updated_at
                FROM jobs ORDER BY updated_at DESC LIMIT ?""",
                (limit,),
            ).fetchall()
        return [JobRecord(**dict(row)) for row in rows]

    def approved_clip_count(self, job_id: str) -> int:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) FROM clips WHERE job_id=? AND status='approved'", (job_id,)
            ).fetchone()
        return int(row[0])

    def recover_interrupted_jobs(self) -> int:
        return self.mark_processing_interrupted(
            "Processing was interrupted. Restart the job to resume from saved checkpoints."
        )

    def mark_processing_interrupted(self, reason: str) -> int:
        """Make active jobs restartable when a server/worker is stopping."""
        with self.database.connect() as connection:
            cursor = connection.execute(
                """UPDATE jobs
                SET status='failed', stage='interrupted',
                    error=?,
                    updated_at=CURRENT_TIMESTAMP
                WHERE status IN ('queued','processing')"""
                , (reason,)
            )
            return cursor.rowcount

    def add_clip(self, clip: ClipRecord) -> None:
        with self.database.connect() as connection:
            connection.execute(
                "INSERT OR REPLACE INTO clips VALUES(?,?,?,?,?,?,?,?)",
                (clip.clip_id, clip.job_id, clip.path, clip.start_seconds, clip.end_seconds, clip.viral_score, clip.quality_score, clip.status),
            )

    def list_clips(self, job_id: str) -> list[ClipRecord]:
        with self.database.connect() as connection:
            rows = connection.execute("SELECT * FROM clips WHERE job_id=? ORDER BY viral_score DESC", (job_id,)).fetchall()
        return [ClipRecord(**dict(row)) for row in rows]

    def get_clip(self, clip_id: str) -> ClipRecord | None:
        with self.database.connect() as connection:
            row = connection.execute("SELECT * FROM clips WHERE clip_id=?", (clip_id,)).fetchone()
        return ClipRecord(**dict(row)) if row else None
