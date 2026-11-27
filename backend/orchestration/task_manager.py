"""Resource-conscious in-process background task executor for local V1."""

import logging
from concurrent.futures import Future, ThreadPoolExecutor

from backend.orchestration.pipeline_manager import PipelineManager

logger = logging.getLogger(__name__)


class TaskManager:
    def __init__(self, pipeline: PipelineManager, max_workers: int = 1) -> None:
        self.pipeline = pipeline
        self.executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="clipper")
        self.futures: dict[str, Future[None]] = {}

    def submit(self, job_id: str) -> None:
        existing = self.futures.get(job_id)
        if existing is not None and not existing.done():
            raise ValueError("This job is already processing.")
        future = self.executor.submit(self.pipeline.process, job_id)
        future.add_done_callback(lambda completed: self._finish(job_id, completed))
        self.futures[job_id] = future

    def _finish(self, job_id: str, future: Future[None]) -> None:
        error = future.exception()
        if error is not None:
            logger.error("Background pipeline failed", exc_info=error)
        self.futures.pop(job_id, None)

    def shutdown(self) -> None:
        self.executor.shutdown(wait=False, cancel_futures=False)
