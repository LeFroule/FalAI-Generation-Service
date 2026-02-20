from __future__ import annotations

import abc

from app.domain.entities.generation.entities import GenerationJob
from app.domain.enums.job_status.enum import JobStatus


class IGenerationJobRepository(abc.ABC):
    @abc.abstractmethod
    async def add(self, job: GenerationJob) -> GenerationJob:
        raise NotImplementedError

    @abc.abstractmethod
    async def get_for_user(self, *, user_id: int, job_id: int) -> GenerationJob | None:
        raise NotImplementedError

    @abc.abstractmethod
    async def get_by_id(self, job_id: int) -> GenerationJob | None:
        raise NotImplementedError

    @abc.abstractmethod
    async def update_status(
        self,
        *,
        job_id: int,
        status: JobStatus,
        result_url: str | None = None,
        error_message: str | None = None,
    ) -> None:
        raise NotImplementedError

    @abc.abstractmethod
    async def set_provider_data(
        self,
        *,
        job_id: int,
        provider_job_id: str,
        status: JobStatus,
        provider: str,
    ) -> None:
        raise NotImplementedError
