from __future__ import annotations

from typing import Optional, Type

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.domain.ports.uow import IUnitOfWork
from app.infrastructure.db.repositories.generation_job.generation_job_repository import SQLAlchemyGenerationJobRepository
from app.infrastructure.db.repositories.user.user_repository import SQLAlchemyUserRepository
from app.infrastructure.db.repositories.webhook_delivery.webhook_delivery_repository import (
    SQLAlchemyWebhookDeliveryRepository,
)


class SQLAlchemyUnitOfWork(IUnitOfWork):
    def __init__(self, session: Optional[AsyncSession] = None) -> None:
        self._external_session = session
        self._session: Optional[AsyncSession] = None

    async def __aenter__(self) -> "SQLAlchemyUnitOfWork":
        if self._external_session is not None:
            self._session = self._external_session
        else:
            self._session = AsyncSessionLocal()

        self.users = SQLAlchemyUserRepository(self._session)
        self.jobs = SQLAlchemyGenerationJobRepository(self._session)
        self.webhook_deliveries = SQLAlchemyWebhookDeliveryRepository(self._session)
        return self

    async def __aexit__(self, exc_type: Optional[Type[BaseException]], exc: Optional[BaseException], tb) -> None:  # noqa: ANN001
        try:
            if exc is not None:
                await self.rollback()
        finally:
            if self._external_session is None and self._session is not None:
                await self._session.close()

    async def commit(self) -> None:
        assert self._session is not None
        await self._session.commit()

    async def rollback(self) -> None:
        assert self._session is not None
        await self._session.rollback()
