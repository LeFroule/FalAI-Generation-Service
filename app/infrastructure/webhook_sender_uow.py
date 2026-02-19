from __future__ import annotations

import asyncio
from typing import Any, Callable, Dict

import httpx

from app.domain.ports.uow import IUnitOfWork
from app.domain.ports.repositories.webhook.webhook_sender.webhook_sender_repository import IWebhookSender


class UowWebhookSender(IWebhookSender):
    def __init__(self, uow_factory: Callable[[], IUnitOfWork]) -> None:
        self._uow_factory = uow_factory

    async def send_with_retries(
        self,
        *,
        job_id: int,
        target_url: str,
        payload: Dict[str, Any],
        max_attempts: int = 5,
        delay_seconds: int = 15,
    ) -> None:
        async with httpx.AsyncClient(timeout=10.0) as client:
            for attempt in range(1, max_attempts + 1):
                try:
                    resp = await client.post(target_url, json=payload)
                    success = 200 <= resp.status_code < 300

                    async with self._uow_factory() as uow:
                        await uow.webhook_deliveries.update_attempt(
                            job_id=job_id,
                            attempt=attempt,
                            success=success,
                            last_status_code=resp.status_code,
                        )
                        await uow.commit()

                    if success:
                        return
                except Exception as exc:  # noqa: BLE001
                    async with self._uow_factory() as uow:
                        await uow.webhook_deliveries.update_attempt(
                            job_id=job_id,
                            attempt=attempt,
                            success=False,
                            last_error=str(exc),
                        )
                        await uow.commit()

                if attempt < max_attempts:
                    await asyncio.sleep(delay_seconds)
