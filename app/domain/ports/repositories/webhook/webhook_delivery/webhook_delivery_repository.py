from __future__ import annotations

import abc

from app.domain.entities.webhook.entities import WebhookDelivery


class IWebhookDeliveryRepository(abc.ABC):
    @abc.abstractmethod
    async def add(self, delivery: WebhookDelivery) -> WebhookDelivery:
        raise NotImplementedError

    @abc.abstractmethod
    async def update_attempt(
        self,
        *,
        job_id: int,
        attempt: int,
        success: bool,
        last_status_code: int | None = None,
        last_error: str | None = None,
    ) -> None:
        raise NotImplementedError
