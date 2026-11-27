"""Persist real pipeline stage transitions."""

from backend.database.repositories import Repository


class ProgressTracker:
    def __init__(self, repository: Repository, job_id: str) -> None:
        self.repository = repository
        self.job_id = job_id

    def stage(self, name: str, progress: int) -> None:
        self.repository.update_job(self.job_id, "processing", name, progress)

    def complete(self) -> None:
        self.repository.update_job(self.job_id, "completed", "complete", 100)

    def fail(self, stage: str, error: Exception) -> None:
        job = self.repository.get_job(self.job_id)
        progress = job.progress if job is not None else 0
        self.repository.update_job(self.job_id, "failed", stage, progress, str(error))
