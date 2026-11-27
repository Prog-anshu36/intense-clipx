"""Start jobs and expose persisted processing state."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status

from backend.api.schemas.processing_schema import ProcessingStatusResponse
from backend.database.repositories import Repository
from backend.dependencies import get_repository, get_task_manager
from backend.orchestration.task_manager import TaskManager

router = APIRouter(prefix="/processing", tags=["processing"])

STAGE_SECONDS = {
    "queued": 30,
    "media_processing": 240,
    "transcription": 2100,
    "content_intelligence": 900,
    "clip_selection": 120,
    "rendering": 1500,
    "quality_control": 300,
}
STAGE_ORDER = list(STAGE_SECONDS)


def _seconds_since(timestamp: str) -> int:
    try:
        return max(0, int((datetime.now() - datetime.fromisoformat(timestamp)).total_seconds()))
    except ValueError:
        return 0


def _estimated_remaining(stage: str, stage_elapsed: int, status: str) -> int | None:
    if status == "completed":
        return 0
    if status == "failed" or stage not in STAGE_SECONDS:
        return None
    current = STAGE_ORDER.index(stage)
    current_remaining = max(0, STAGE_SECONDS[stage] - stage_elapsed)
    return current_remaining + sum(STAGE_SECONDS[name] for name in STAGE_ORDER[current + 1 :])


def _response(job, repository: Repository) -> ProcessingStatusResponse:
    elapsed = _seconds_since(job.created_at)
    stage_elapsed = _seconds_since(job.updated_at)
    return ProcessingStatusResponse(
        job_id=job.job_id,
        status=job.status,
        stage=job.stage,
        progress=job.progress,
        error=job.error,
        elapsed_seconds=elapsed,
        stage_elapsed_seconds=stage_elapsed,
        estimated_remaining_seconds=_estimated_remaining(job.stage, stage_elapsed, job.status),
        approved_clip_count=repository.approved_clip_count(job.job_id),
    )


@router.post("/{job_id}/start", response_model=ProcessingStatusResponse, status_code=status.HTTP_202_ACCEPTED)
def start_processing(
    job_id: str,
    repository: Repository = Depends(get_repository),  # noqa: B008
    tasks: TaskManager = Depends(get_task_manager),  # noqa: B008
) -> ProcessingStatusResponse:
    job = repository.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Processing job not found.")
    if job.status in {"queued", "processing"}:
        raise HTTPException(status_code=409, detail="This job is already processing.")
    try:
        repository.update_job(job_id, "queued", "queued", 1)
        tasks.submit(job_id)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return _response(repository.get_job(job_id), repository)


@router.get("/recent", response_model=list[ProcessingStatusResponse])
def recent_processing(
    repository: Repository = Depends(get_repository),  # noqa: B008
) -> list[ProcessingStatusResponse]:
    return [_response(job, repository) for job in repository.list_recent_jobs()]


@router.get("/{job_id}", response_model=ProcessingStatusResponse)
def processing_status(
    job_id: str,
    repository: Repository = Depends(get_repository),  # noqa: B008
) -> ProcessingStatusResponse:
    job = repository.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Processing job not found.")
    return _response(job, repository)
