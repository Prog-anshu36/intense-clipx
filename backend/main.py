"""FastAPI application factory and HTTP configuration."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.api.routes.clips import router as clips_router
from backend.api.routes.health import router as health_router
from backend.api.routes.processing import router as processing_router
from backend.api.routes.upload import router as upload_router
from backend.config import get_settings
from backend.core.logging_config import configure_logging
from backend.database.connection import Database
from backend.database.repositories import Repository
from backend.dependencies import get_repository, get_task_manager


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        repository = Repository(Database(settings.database_path))
        if not settings.skip_job_recovery:
            repository.recover_interrupted_jobs()
        try:
            yield
        finally:
            # Do not leave a false "processing" state when the local server
            # is stopped.  Saved transcript/candidate checkpoints make these
            # jobs explicitly restartable from the UI.
            get_repository().mark_processing_interrupted(
                "The local processing service stopped. Restart the job to resume from saved checkpoints."
            )
            get_task_manager().shutdown()

    app = FastAPI(title=settings.app_name, version="0.1.0", debug=settings.app_debug, lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )
    app.include_router(health_router, prefix="/api/v1")
    app.include_router(upload_router, prefix="/api/v1")
    app.include_router(processing_router, prefix="/api/v1")
    app.include_router(clips_router, prefix="/api/v1")
    # Serve the compiled React interface from the same local server as the
    # API, so normal use needs one command and one browser tab.
    frontend_dist = Path(__file__).resolve().parent.parent / "frontend" / "dist"
    if frontend_dist.is_dir():
        app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")
    return app


app = create_app()
