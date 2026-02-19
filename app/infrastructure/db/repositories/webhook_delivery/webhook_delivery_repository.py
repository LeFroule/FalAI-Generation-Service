from __future__ import annotations

from datetime import datetime, UTC

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.webhook.entities import WebhookDelivery
from app.domain.ports.repositories.webhook.webhook_delivery.webhook_delivery_repository import IWebhookDeliveryRepository
from app.infrastructure.db.models.webhook_deliveries.models import DBWebhookDelivery


def _to_entity(db: DBWebhookDelivery) -> WebhookDelivery:
    return WebhookDelivery(
        id=db.id,
        job_id=db.job_id,
        target_url=db.target_url,
        attempt=db.attempt,
        success=db.success,
        last_status_code=db.last_status_code,
        last_error=db.last_error,
        created_at=db.created_at,
        updated_at=db.updated_at,
    )


class SQLAlchemyWebhookDeliveryRepository(IWebhookDeliveryRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, delivery: WebhookDelivery) -> WebhookDelivery:
        db = DBWebhookDelivery(
            job_id=delivery.job_id,
            target_url=delivery.target_url,
            attempt=delivery.attempt,
            success=delivery.success,
            last_status_code=delivery.last_status_code,
            last_error=delivery.last_error,
            created_at=delivery.created_at if delivery.created_at else datetime.now(UTC),
            updated_at=delivery.updated_at if delivery.updated_at else datetime.now(UTC),
        )
        self._session.add(db)
        await self._session.flush()
        await self._session.refresh(db)
        return _to_entity(db)

    async def update_attempt(
        self,
        *,
        job_id: int,
        attempt: int,
        success: bool,
        last_status_code: int | None = None,
        last_error: str | None = None,
    ) -> None:
        values = {"attempt": attempt, "success": success, "updated_at": datetime.now(UTC)}
        if last_status_code is not None:
            values["last_status_code"] = last_status_code
        if last_error is not None:
            values["last_error"] = last_error
        await self._session.execute(
            update(DBWebhookDelivery).where(DBWebhookDelivery.job_id == job_id).values(**values)
        )
