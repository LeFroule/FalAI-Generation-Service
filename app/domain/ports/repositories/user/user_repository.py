from __future__ import annotations

import abc

from app.domain.entities.user.entities import User


class IUserRepository(abc.ABC):
    @abc.abstractmethod
    async def get_by_api_key(self, api_key: str) -> User | None:
        raise NotImplementedError

    @abc.abstractmethod
    async def get_by_id(self, user_id: int) -> User | None:
        raise NotImplementedError

    @abc.abstractmethod
    async def get_by_external_id(self, external_id: str) -> User | None:
        raise NotImplementedError

    @abc.abstractmethod
    async def add(self, user: User) -> User:
        raise NotImplementedError

    @abc.abstractmethod
    async def update_balance(self, user_id: int, new_balance: int) -> None:
        raise NotImplementedError
