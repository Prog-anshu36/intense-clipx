"""Retrieve approved clip metadata."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from fastapi import APIRouter, Depends, HTTPException
from fastapi.background import BackgroundTasks
from fastapi.responses import FileResponse

from backend.api.schemas.clip_schema import ClipResponse
from backend.config import Settings
from backend.database.repositories import Repository
from backend.dependencies import get_app_settings, get_repository

router = APIRouter(prefix="/clips", tags=["clips"])


@router.get("/jobs/{job_id}", response_model=list[ClipResponse])
def list_job_clips(
    job_id: str,
    repository: Repository = Depends(get_repository),  # noqa: B008
) -> list[ClipResponse]:
    return [
        ClipResponse(
            clip_id=clip.clip_id,
            job_id=clip.job_id,
            start_seconds=clip.start_seconds,
            end_seconds=clip.end_seconds,
            viral_score=clip.viral_score,
            quality_score=clip.quality_score,
            status=clip.status,
            download_url=f"/api/v1/clips/{clip.clip_id}/download",
        )
        for clip in repository.list_clips(job_id)
    ]


@router.get("/{clip_id}/download")
def download_clip(
    clip_id: str,
    repository: Repository = Depends(get_repository),  # noqa: B008
    settings: Settings = Depends(get_app_settings),  # noqa: B008
) -> FileResponse:
    clip = repository.get_clip(clip_id)
    if clip is None or clip.status != "approved":
        raise HTTPException(status_code=404, detail="Approved clip not found.")
    path = Path(clip.path).resolve()
    approved_root = (settings.storage_root / "approved").resolve()
    if approved_root not in path.parents or not path.is_file():
        raise HTTPException(status_code=404, detail="Approved clip file not found.")
    return FileResponse(path, media_type="video/mp4", filename=path.name)


@router.get("/jobs/{job_id}/download")
def download_job_clips(
    job_id: str,
    background_tasks: BackgroundTasks,
    repository: Repository = Depends(get_repository),  # noqa: B008
    settings: Settings = Depends(get_app_settings),  # noqa: B008
) -> FileResponse:
    clips = [clip for clip in repository.list_clips(job_id) if clip.status == "approved"]
    paths = [Path(clip.path).resolve() for clip in clips]
    approved_root = (settings.storage_root / "approved").resolve()
    paths = [path for path in paths if approved_root in path.parents and path.is_file()]
    if not paths:
        raise HTTPException(status_code=404, detail="No approved clips are available.")
    archive = (settings.storage_root / "temporary" / f"{job_id}-approved.zip").resolve()
    archive.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive, "w", compression=ZIP_DEFLATED, compresslevel=1) as output:
        for index, path in enumerate(paths, start=1):
            output.write(path, arcname=f"intensity-clip-{index:02d}.mp4")
    background_tasks.add_task(archive.unlink, missing_ok=True)
    return FileResponse(archive, media_type="application/zip", filename="intensity-clips.zip")
