from __future__ import annotations

import asyncio
import logging

from app.application.use_cases.process_job.use_case import ProcessGenerationJobUseCase, ProcessJobCommand
from app.infrastructure.db.uow import SQLAlchemyUnitOfWork
from app.infrastructure.metrics import PrometheusMetrics
from app.infrastructure.provider import ProviderManagerAdapter
from app.infrastructure.webhook_sender_uow import UowWebhookSender


logger = logging.getLogger(__name__)


async def _process_job(job_id: int) -> None:
    def uow_factory() -> SQLAlchemyUnitOfWork:
        return SQLAlchemyUnitOfWork()

    provider = ProviderManagerAdapter()
    webhook_sender = UowWebhookSender(uow_factory)
    metrics = PrometheusMetrics()

    try:
        await ProcessGenerationJobUseCase().execute(
            uow_factory=uow_factory,
            provider=provider,
            webhook_sender=webhook_sender,
            metrics=metrics,
            cmd=ProcessJobCommand(job_id=job_id),
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception("Error processing job %s: %s", job_id, exc)


def enqueue_job(job_id: int) -> None:
    asyncio.create_task(_process_job(job_id))

