"""Construct and execute one concrete pipeline per job."""

from backend.config import Settings
from backend.database.repositories import Repository
from backend.orchestration.pipeline import Pipeline


class PipelineManager:
    def __init__(self, settings: Settings, repository: Repository) -> None:
        self.settings = settings
        self.repository = repository

    def process(self, job_id: str) -> None:
        Pipeline(self.settings, self.repository).run(job_id)
