from __future__ import annotations

import abc


class IBackgroundTaskQueue(abc.ABC):
    @abc.abstractmethod
    def enqueue_process_job(self, job_id: int) -> None:
        raise NotImplementedError
