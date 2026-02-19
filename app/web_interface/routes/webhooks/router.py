from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.application.use_cases.topup.use_case import ProcessTopupUseCase, TopupCommand

from app.domain.ports.uow import IUnitOfWork
from app.web_interface.dependencies import get_uow

router = APIRouter(prefix="/webhook", tags=["webhooks"])

class WebhookTopupRequest(BaseModel):
    external_user_id: str
    amount: int


@router.post("/topup")
async def webhook_topup(
    payload: WebhookTopupRequest,
    uow: IUnitOfWork = Depends(get_uow),
) -> dict:
    await ProcessTopupUseCase().execute(
        uow=uow,
        cmd=TopupCommand(external_user_id=payload.external_user_id, amount=payload.amount),
    )
    return {"status": "ok"}

