from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import datetime, UTC
from typing import Callable

from app.domain.entities.webhook.entities import WebhookDelivery
from app.domain.enums.job_status.enum import JobStatus
from app.domain.ports.repositories.provider.provider_repository import IGenerationProvider
from app.domain.ports.uow import IUnitOfWork
from app.domain.ports.repositories.webhook.webhook_sender.webhook_sender_repository import IWebhookSender
from app.domain.ports.repositories.metrics.metrics_repository import IMetrics


@dataclass(slots=True)
class ProcessJobCommand:
    job_id: int


class ProcessGenerationJobUseCase:
    async def execute(
        self,
        *,
        uow_factory: Callable[[], IUnitOfWork],
        provider: IGenerationProvider,
        webhook_sender: IWebhookSender,
        metrics: IMetrics,
        cmd: ProcessJobCommand,
        max_polls: int = 60,
        delay_seconds: int = 3,
    ) -> None:
        async with uow_factory() as uow:
            job = await uow.jobs.get_by_id(cmd.job_id)
            if job is None:
                return
            await uow.jobs.update_status(job_id=job.id, status=JobStatus.processing)
            await uow.commit()

        try:
            for _ in range(max_polls):
                async with uow_factory() as uow:
                    job = await uow.jobs.get_by_id(cmd.job_id)
                    if job is None:
                        return

                    status = await provider.get_status(job.provider_job_id or "", job.provider)
                    state = str(status.get("status", "")).lower()

                    if state == "completed":
                        result_url = status.get("result_url")
                        await uow.jobs.update_status(
                            job_id=job.id,
                            status=JobStatus.completed,
                            result_url=result_url,
                        )
                        await uow.commit()

                        metrics.generation_succeeded(job.type)
                        metrics.generation_cost(job.cost or 0.0)

                        if job.callback_url:
                            delivery = WebhookDelivery(
                                id=0,
                                job_id=job.id,
                                target_url=job.callback_url,
                                attempt=0,
                                success=False,
                                last_status_code=None,
                                last_error=None,
                                created_at=datetime.now(UTC),
                                updated_at=datetime.now(UTC),
                            )
                            await uow.webhook_deliveries.add(delivery)
                            await uow.commit()

                            await webhook_sender.send_with_retries(
                                job_id=job.id,
                                target_url=job.callback_url,
                                payload={
                                    "job_id": job.id,
                                    "status": JobStatus.completed.value,
                                    "result_url": result_url,
                                },
                            )
                        return

                    if state in ("failed", "error"):
                        await uow.jobs.update_status(
                            job_id=job.id,
                            status=JobStatus.failed,
                            error_message="Generation failed in provider",
                        )
                        await uow.commit()
                        metrics.generation_failed(job.type)
                        break

                await asyncio.sleep(delay_seconds)
            else:
                async with uow_factory() as uow:
                    job = await uow.jobs.get_by_id(cmd.job_id)
                    if job is None:
                        return
                    await uow.jobs.update_status(
                        job_id=job.id,
                        status=JobStatus.failed,
                        error_message="Provider timeout",
                    )
                    await uow.commit()
                    metrics.generation_failed(job.type)
        except Exception as exc:  # noqa: BLE001
            async with uow_factory() as uow:
                job = await uow.jobs.get_by_id(cmd.job_id)
                if job is None:
                    return
                await uow.jobs.update_status(
                    job_id=job.id,
                    status=JobStatus.failed,
                    error_message=str(exc),
                )
                await uow.commit()
                metrics.generation_failed(job.type)

        async with uow_factory() as uow:
            job = await uow.jobs.get_by_id(cmd.job_id)
            if job is None:
                return
            if job.status == JobStatus.failed and job.cost:
                user = await uow.users.get_by_id(job.user_id)
                if user is not None:
                    await uow.users.update_balance(user.id, user.balance + int(job.cost))
                    await uow.commit()
