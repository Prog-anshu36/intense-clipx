def test_upload_rejects_unsupported_file_type(client):
    response = client.post(
        "/api/v1/uploads",
        files={"video": ("malware.exe", b"not a video", "application/octet-stream")},
    )

    assert response.status_code == 422
    assert "Unsupported" in response.json()["detail"]


def test_browser_app_is_served_from_the_backend(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "INTENSITY" in response.text


def test_processing_status_and_start_use_persisted_job(client, tmp_path):
    from backend.database.connection import Database
    from backend.database.repositories import Repository
    from backend.dependencies import get_repository, get_task_manager

    repository = Repository(Database(tmp_path / "test.db"))
    repository.create_job("job-1", str(tmp_path / "source.mp4"))

    class FakeTasks:
        def submit(self, job_id):
            assert job_id == "job-1"

    app = client.app
    app.dependency_overrides[get_repository] = lambda: repository
    app.dependency_overrides[get_task_manager] = lambda: FakeTasks()
    try:
        response = client.post("/api/v1/processing/job-1/start")
        status_response = client.get("/api/v1/processing/job-1")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 202
    assert status_response.json()["status"] == "queued"
    assert status_response.json()["progress"] == 1


def test_approved_clip_can_be_listed_and_downloaded(client, tmp_path):
    from backend.config import Settings
    from backend.database.connection import Database
    from backend.database.models import ClipRecord
    from backend.database.repositories import Repository
    from backend.dependencies import get_app_settings, get_repository

    approved = tmp_path / "approved" / "job-1"
    approved.mkdir(parents=True)
    clip_path = approved / "clip.mp4"
    clip_path.write_bytes(b"video")
    repository = Repository(Database(tmp_path / "test.db"))
    repository.add_clip(ClipRecord("clip-1", "job-1", str(clip_path), 10, 60, 90, 95, "approved"))

    app = client.app
    app.dependency_overrides[get_repository] = lambda: repository
    app.dependency_overrides[get_app_settings] = lambda: Settings(storage_root=tmp_path)
    try:
        listing = client.get("/api/v1/clips/jobs/job-1")
        download = client.get("/api/v1/clips/clip-1/download")
        download_all = client.get("/api/v1/clips/jobs/job-1/download")
    finally:
        app.dependency_overrides.clear()

    assert listing.status_code == 200
    assert "path" not in listing.json()[0]
    assert download.content == b"video"
    assert download_all.status_code == 200
    assert download_all.content.startswith(b"PK")


def test_interrupted_jobs_are_recoverable(tmp_path):
    from backend.database.connection import Database
    from backend.database.repositories import Repository

    repository = Repository(Database(tmp_path / "recovery.db"))
    repository.create_job("job-1", str(tmp_path / "source.mp4"))
    repository.update_job("job-1", "processing", "content_intelligence", 55)

    assert repository.recover_interrupted_jobs() == 1
    recovered = repository.get_job("job-1")
    assert recovered.status == "failed"
    assert recovered.progress == 55
    assert "resume" in recovered.error.lower()
