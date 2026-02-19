from __future__ import annotations

import secrets
from dataclasses import dataclass
from datetime import datetime, UTC

from app.domain.entities.user.entities import User
from app.domain.ports.uow import IUnitOfWork


@dataclass(slots=True)
class TopupCommand:
    external_user_id: str
    amount: int


class ProcessTopupUseCase:
    async def execute(self, *, uow: IUnitOfWork, cmd: TopupCommand) -> None:
        async with uow:
            user = await uow.users.get_by_external_id(cmd.external_user_id)
            if user is None:
                user = User(
                    id=0,
                    external_id=cmd.external_user_id,
                    api_key=secrets.token_urlsafe(32),
                    balance=0,
                    callback_url=None,
                    is_active=True,
                    created_at=datetime.now(UTC),
                )
                user = await uow.users.add(user)

            await uow.users.update_balance(user.id, user.balance + cmd.amount)
            await uow.commit()
