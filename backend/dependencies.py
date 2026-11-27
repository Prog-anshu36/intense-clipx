"""Shared FastAPI dependencies."""

from functools import lru_cache

from backend.config import Settings, get_settings
from backend.database.connection import Database
from backend.database.repositories import Repository
from backend.ingestion.ingestion_service import IngestionService
from backend.orchestration.pipeline_manager import PipelineManager
from backend.orchestration.task_manager import TaskManager


def get_app_settings() -> Settings:
    return get_settings()


@lru_cache
def get_ingestion_service() -> IngestionService:
    return IngestionService(get_settings())


@lru_cache
def get_repository() -> Repository:
    return Repository(Database(get_settings().database_path))


@lru_cache
def get_task_manager() -> TaskManager:
    settings = get_settings()
    return TaskManager(PipelineManager(settings, get_repository()), settings.pipeline_max_workers)
