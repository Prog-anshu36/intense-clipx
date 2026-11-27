"""Health endpoint for service monitoring and foundation verification."""

from fastapi import APIRouter

from backend.api.schemas.health_schema import HealthResponse
from backend.config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(status="healthy", service=settings.app_name, environment=settings.app_environment)
