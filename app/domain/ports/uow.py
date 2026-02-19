from __future__ import annotations

import abc

from app.domain.ports.repositories.generation.generation_repository import IGenerationJobRepository
from app.domain.ports.repositories.user.user_repository import IUserRepository
from app.domain.ports.repositories.webhook.webhook_delivery.webhook_delivery_repository import IWebhookDeliveryRepository


class IUnitOfWork(abc.ABC):
    users: IUserRepository
    jobs: IGenerationJobRepository
    webhook_deliveries: IWebhookDeliveryRepository

    @abc.abstractmethod
    async def __aenter__(self) -> "IUnitOfWork":
        raise NotImplementedError

    @abc.abstractmethod
    async def __aexit__(self, exc_type, exc, tb) -> None:  # noqa: ANN001
        raise NotImplementedError

    @abc.abstractmethod
    async def commit(self) -> None:
        raise NotImplementedError

    @abc.abstractmethod
    async def rollback(self) -> None:
        raise NotImplementedError
