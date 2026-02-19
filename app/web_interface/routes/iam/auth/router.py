from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.application.use_cases.iam.auth.use_case import GetOrCreateUserByExternalIdUseCase
from app.domain.ports.uow import IUnitOfWork
from app.web_interface.dependencies import get_uow

router = APIRouter(tags=["iam"])


class AuthRequest(BaseModel):
    external_user_id: str


class AuthResponse(BaseModel):
    external_user_id: str
    api_key: str


@router.post("/iam", response_model=AuthResponse)
async def auth(
    body: AuthRequest,
    uow: IUnitOfWork = Depends(get_uow),
) -> AuthResponse:
    result = await GetOrCreateUserByExternalIdUseCase().execute(
        uow=uow,
        external_user_id=body.external_user_id,
    )
    return AuthResponse(external_user_id=result.external_user_id, api_key=result.api_key)

