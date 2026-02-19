import asyncio

from app.domain.ports.repositories.task_queue.task_queue_repository import IBackgroundTaskQueue
from app.infrastructure.tasks import _process_job


class InProcessBackgroundTaskQueue(IBackgroundTaskQueue):
    def enqueue_process_job(self, job_id: int) -> None:
        asyncio.create_task(_process_job(job_id))
