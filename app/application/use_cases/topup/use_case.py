from __future__ import annotations

from dataclasses import dataclass

from fastapi import HTTPException, status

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
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid API key",
                )

            await uow.users.update_balance(user.id, user.balance + cmd.amount)
            await uow.commit()
