from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(slots=True)
class User:
    id: int
    external_id: str
    api_key: str
    balance: int
    callback_url: Optional[str]
    is_active: bool
    created_at: datetime
