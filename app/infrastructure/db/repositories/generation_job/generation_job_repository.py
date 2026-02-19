from __future__ import annotations

from datetime import datetime, UTC
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.generation.entities import GenerationJob
from app.domain.enums.job_status.enum import JobStatus
from app.domain.ports.repositories.generation.generation_repository import IGenerationJobRepository
from app.infrastructure.db.models.generation_job.models import DBGenerationJob


def _to_entity(db: DBGenerationJob) -> GenerationJob:
    return GenerationJob(
        id=db.id,
        user_id=db.user_id,
        type=db.type,
        prompt=db.prompt,
        input_image_url=db.input_image_url,
        provider=db.provider,
        provider_job_id=db.provider_job_id,
        status=db.status,
        result_url=db.result_url,
        error_message=db.error_message,
        cost=db.cost,
        callback_url=db.callback_url,
        created_at=db.created_at,
        updated_at=db.updated_at,
    )


class SQLAlchemyGenerationJobRepository(IGenerationJobRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, job: GenerationJob) -> GenerationJob:
        db_job = DBGenerationJob(
            user_id=job.user_id,
            type=job.type,
            prompt=job.prompt,
            input_image_url=job.input_image_url,
            provider=job.provider,
            provider_job_id=job.provider_job_id,
            status=job.status,
            result_url=job.result_url,
            error_message=job.error_message,
            cost=job.cost,
            callback_url=job.callback_url,
            created_at=job.created_at if job.created_at else datetime.now(UTC),
            updated_at=job.updated_at if job.updated_at else datetime.now(UTC),
        )
        self._session.add(db_job)
        await self._session.flush()
        await self._session.refresh(db_job)
        return _to_entity(db_job)

    async def get_for_user(self, *, user_id: int, job_id: int) -> Optional[GenerationJob]:
        stmt = select(DBGenerationJob).where(DBGenerationJob.id == job_id, DBGenerationJob.user_id == user_id)
        result = await self._session.execute(stmt)
        db_job = result.scalar_one_or_none()
        return _to_entity(db_job) if db_job else None

    async def get_by_id(self, job_id: int) -> Optional[GenerationJob]:
        stmt = select(DBGenerationJob).where(DBGenerationJob.id == job_id)
        result = await self._session.execute(stmt)
        db_job = result.scalar_one_or_none()
        return _to_entity(db_job) if db_job else None

    async def update_status(
        self,
        *,
        job_id: int,
        status: JobStatus,
        result_url: Optional[str] = None,
        error_message: Optional[str] = None,
    ) -> None:
        values = {"status": status, "updated_at": datetime.now(UTC)}
        if result_url is not None:
            values["result_url"] = result_url
        if error_message is not None:
            values["error_message"] = error_message
        await self._session.execute(update(DBGenerationJob).where(DBGenerationJob.id == job_id).values(**values))

    async def set_provider_data(
        self,
        *,
        job_id: int,
        provider_job_id: str,
        status: JobStatus,
        provider: str,
    ) -> None:
        await self._session.execute(
            update(DBGenerationJob)
            .where(DBGenerationJob.id == job_id)
            .values(
                provider_job_id=provider_job_id,
                status=status,
                provider=provider,
                updated_at=datetime.now(UTC),
            )
        )
