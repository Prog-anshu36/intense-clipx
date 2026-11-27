"""Video upload endpoint."""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from backend.api.schemas.upload_schema import UploadResponse
from backend.core.exceptions import MediaProbeError, UploadValidationError
from backend.database.repositories import Repository
from backend.dependencies import get_ingestion_service, get_repository
from backend.ingestion.ingestion_service import IngestionService

router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post("", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    video: UploadFile = File(...),  # noqa: B008
    service: IngestionService = Depends(get_ingestion_service),  # noqa: B008
    repository: Repository = Depends(get_repository),  # noqa: B008
) -> UploadResponse:
    try:
        result = await service.ingest(video)
        repository.create_job(result.job_id, str(service.paths.input_directory / result.stored_filename))
        return result
    except (UploadValidationError, MediaProbeError) as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)) from error
