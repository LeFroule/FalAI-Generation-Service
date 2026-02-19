from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.rate_limiter import rate_limiter
from app.domain.entities.user.entities import User

from app.domain.ports.uow import IUnitOfWork
from app.infrastructure.db.uow import SQLAlchemyUnitOfWork


async def get_uow(session: AsyncSession = Depends(get_session)) -> IUnitOfWork:
    return SQLAlchemyUnitOfWork(session=session)


async def get_current_user(
    x_api_key: str = Header(..., alias="X-API-Key"),
    uow: IUnitOfWork = Depends(get_uow),
) -> User:
    rate_limiter.check(x_api_key)

    async with uow:
        user = await uow.users.get_by_api_key(x_api_key)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API key",
            )
        return user
