from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.domain.entities.user.entities import User
from app.web_interface.dependencies import get_current_user

router = APIRouter(prefix="/user", tags=["user"])


class UserBalanceResponse(BaseModel):
    balance: int


@router.get("/me/balance", response_model=UserBalanceResponse)
async def get_balance(current_user: User = Depends(get_current_user)) -> UserBalanceResponse:
    return UserBalanceResponse(balance=current_user.balance)
