"""Application configuration loaded from the environment."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "INTENSITY CLIPPER"
    app_environment: str = "development"
    app_debug: bool = False
    skip_job_recovery: bool = False
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    allowed_origins: str = "http://localhost:5173"
    storage_root: Path = Path("storage")
    max_upload_size_mb: int = 2048
    log_level: str = "INFO"
    ffprobe_path: str = "ffprobe"
    ffmpeg_path: str = "ffmpeg"
    whisper_model: str = "base"
    whisper_compute_type: str = "int8"
    llm_base_url: str = "http://127.0.0.1:1234/v1"
    llm_model: str = "local-model"
    llm_timeout_seconds: int = 105
    llm_max_output_tokens: int = 384
    llm_quality_review: bool = False
    transcript_chunk_max_characters: int = 6000
    transcript_chunk_overlap_segments: int = 2
    viral_hook_weight: float = 0.20
    viral_emotion_weight: float = 0.15
    viral_story_weight: float = 0.15
    viral_information_weight: float = 0.15
    viral_curiosity_weight: float = 0.15
    viral_context_weight: float = 0.10
    viral_conclusion_weight: float = 0.10
    database_path: Path = Path("storage/intensity_clipper.db")
    pipeline_max_workers: int = 1
    max_output_clips: int = 5
    render_preset: str = "veryfast"
    render_crf: int = 20
    upload_chunk_size_bytes: int = 1024 * 1024

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
