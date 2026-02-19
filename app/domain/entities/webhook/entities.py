from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(slots=True)
class WebhookDelivery:
    id: int
    job_id: int
    target_url: str
    attempt: int
    success: bool
    last_status_code: Optional[int]
    last_error: Optional[str]
    created_at: datetime
    updated_at: datetime
