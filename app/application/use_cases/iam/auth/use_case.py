from __future__ import annotations

import secrets
from dataclasses import dataclass
from datetime import datetime, UTC

from app.domain.entities.user.entities import User
from app.domain.ports.uow import IUnitOfWork


@dataclass(slots=True)
class AuthResult:
    external_user_id: str
    api_key: str


class GetOrCreateUserByExternalIdUseCase:
    async def execute(self, *, uow: IUnitOfWork, external_user_id: str) -> AuthResult:
        async with uow:
            existing = await uow.users.get_by_external_id(external_user_id)
            if existing is not None:
                return AuthResult(external_user_id=existing.external_id, api_key=existing.api_key)

            user = User(
                id=0,
                external_id=external_user_id,
                api_key=secrets.token_urlsafe(32),
                balance=0,
                callback_url=None,
                is_active=True,
                created_at=datetime.now(UTC),
            )
            created = await uow.users.add(user)
            await uow.commit()
            return AuthResult(external_user_id=created.external_id, api_key=created.api_key)
