from __future__ import annotations

from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.user.entities import User
from app.domain.ports.repositories.user.user_repository import IUserRepository
from app.infrastructure.db.models.user.models import DBUser


def _to_entity(db: DBUser) -> User:
    return User(
        id=db.id,
        external_id=db.external_id,
        api_key=db.api_key,
        balance=db.balance,
        callback_url=db.callback_url,
        is_active=db.is_active,
        created_at=db.created_at,
    )


class SQLAlchemyUserRepository(IUserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_api_key(self, api_key: str) -> Optional[User]:
        stmt = select(DBUser).where(DBUser.api_key == api_key, DBUser.is_active.is_(True))
        result = await self._session.execute(stmt)
        db_user = result.scalar_one_or_none()
        return _to_entity(db_user) if db_user else None

    async def get_by_id(self, user_id: int) -> Optional[User]:
        stmt = select(DBUser).where(DBUser.id == user_id)
        result = await self._session.execute(stmt)
        db_user = result.scalar_one_or_none()
        return _to_entity(db_user) if db_user else None

    async def get_by_external_id(self, external_id: str) -> Optional[User]:
        stmt = select(DBUser).where(DBUser.external_id == external_id)
        result = await self._session.execute(stmt)
        db_user = result.scalar_one_or_none()
        return _to_entity(db_user) if db_user else None

    async def add(self, user: User) -> User:
        db_user = DBUser(
            external_id=user.external_id,
            api_key=user.api_key,
            balance=user.balance,
            callback_url=user.callback_url,
            is_active=user.is_active,
            created_at=user.created_at,
        )
        self._session.add(db_user)
        await self._session.flush()
        await self._session.refresh(db_user)
        return _to_entity(db_user)

    async def update_balance(self, user_id: int, new_balance: int) -> None:
        await self._session.execute(
            update(DBUser).where(DBUser.id == user_id).values(balance=new_balance)
        )
