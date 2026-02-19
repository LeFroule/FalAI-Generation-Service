from __future__ import annotations

import abc
from typing import Optional

from app.domain.entities.generation.entities import GenerationJob
from app.domain.enums.job_status.enum import JobStatus


class IGenerationJobRepository(abc.ABC):
    @abc.abstractmethod
    async def add(self, job: GenerationJob) -> GenerationJob:
        raise NotImplementedError

    @abc.abstractmethod
    async def get_for_user(self, *, user_id: int, job_id: int) -> Optional[GenerationJob]:
        raise NotImplementedError

    @abc.abstractmethod
    async def get_by_id(self, job_id: int) -> Optional[GenerationJob]:
        raise NotImplementedError

    @abc.abstractmethod
    async def update_status(
        self,
        *,
        job_id: int,
        status: JobStatus,
        result_url: Optional[str] = None,
        error_message: Optional[str] = None,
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
