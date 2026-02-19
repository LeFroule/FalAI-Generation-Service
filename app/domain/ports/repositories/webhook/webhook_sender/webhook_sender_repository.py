from __future__ import annotations

import abc
from typing import Any, Dict


class IWebhookSender(abc.ABC):
    @abc.abstractmethod
    async def send_with_retries(
        self,
        *,
        job_id: int,
        target_url: str,
        payload: Dict[str, Any],
        max_attempts: int = 5,
        delay_seconds: int = 15,
    ) -> None:
        raise NotImplementedError
