from __future__ import annotations

from dataclasses import dataclass

from app.domain.entities.generation.entities import GenerationJob
from app.domain.errors import JobNotFound
from app.domain.ports.uow import IUnitOfWork


@dataclass(slots=True)
class GetJobStatusQuery:
    user_id: int
    job_id: int


@dataclass(slots=True)
class GetJobStatusResult:
    job: GenerationJob


class GetJobForUserUseCase:
    async def execute(self, *, uow: IUnitOfWork, query: GetJobStatusQuery) -> GetJobStatusResult:
        async with uow:
            job = await uow.jobs.get_for_user(user_id=query.user_id, job_id=query.job_id)
            if job is None:
                raise JobNotFound("Job not found")
            return GetJobStatusResult(job=job)
