import time
from collections import deque
from typing import Deque, Dict

from fastapi import HTTPException, status

from app.core.config import get_settings


settings = get_settings()


class InMemoryRateLimiter:
    def __init__(self) -> None:
        self._calls: Dict[str, Deque[float]] = {}
        self._blocked_until: Dict[str, float] = {}

    def check(self, key: str) -> None:
        now = time.time()

        blocked_until = self._blocked_until.get(key)
        if blocked_until and blocked_until > now:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded, temporarily blocked",
            )

        window_start = now - 60
        q = self._calls.setdefault(key, deque())

        while q and q[0] < window_start:
            q.popleft()

        if len(q) >= settings.rate_limit_per_minute:
            self._blocked_until[key] = now + settings.rate_limit_block_seconds
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded, blocked for 60 seconds",
            )

        q.append(now)


rate_limiter = InMemoryRateLimiter()

