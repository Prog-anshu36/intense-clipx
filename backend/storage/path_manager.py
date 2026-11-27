"""Safe, deterministic paths for local storage assets."""

from pathlib import Path

from backend.core.exceptions import UploadValidationError


class PathManager:
    def __init__(self, storage_root: Path) -> None:
        self.storage_root = storage_root.resolve()

    @property
    def input_directory(self) -> Path:
        return self._directory("input")

    @property
    def temporary_directory(self) -> Path:
        return self._directory("temporary")

    @property
    def audio_directory(self) -> Path:
        return self._directory("audio")

    @property
    def frames_directory(self) -> Path:
        return self._directory("frames")

    def audio_path(self, job_id: str, suffix: str = ".wav") -> Path:
        return self._safe_child(self.audio_directory / f"{job_id}{suffix}")

    def frames_path(self, job_id: str) -> Path:
        return self._directory(f"frames/{job_id}")

    def transcript_path(self, job_id: str) -> Path:
        return self._safe_child(self._directory("transcripts") / f"{job_id}.json")

    def candidate_path(self, job_id: str) -> Path:
        return self._safe_child(self._directory("candidates") / f"{job_id}.json")

    def rendered_directory(self, job_id: str) -> Path:
        return self._directory(f"rendered/{job_id}")

    def approved_directory(self, job_id: str) -> Path:
        return self._directory(f"approved/{job_id}")

    def failed_directory(self, job_id: str) -> Path:
        return self._directory(f"failed/{job_id}")

    def upload_path(self, job_id: str, suffix: str) -> Path:
        return self._safe_child(self.input_directory / f"{job_id}{suffix.lower()}")

    def temporary_upload_path(self, job_id: str) -> Path:
        return self._safe_child(self.temporary_directory / f"{job_id}.uploading")

    def _directory(self, name: str) -> Path:
        directory = self.storage_root / name
        directory.mkdir(parents=True, exist_ok=True)
        return self._safe_child(directory)

    def _safe_child(self, candidate: Path) -> Path:
        resolved = candidate.resolve()
        if resolved != self.storage_root and self.storage_root not in resolved.parents:
            raise UploadValidationError("Unsafe storage path.")
        return resolved
