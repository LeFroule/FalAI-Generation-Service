from __future__ import annotations

import abc
from typing import Optional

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
        last_status_code: Optional[int] = None,
        last_error: Optional[str] = None,
    ) -> None:
        raise NotImplementedError
