from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.entities.account_entity import AccountResponse, DepositRequest
from app.services.account_not_found_error import AccountNotFoundError
from app.services.deposit_service import DepositService

router = APIRouter(tags=["accounts"])


@router.post("/accounts/{account_id}/deposits", response_model=AccountResponse)
def deposit(account_id: UUID, request: DepositRequest, session: Session = Depends(get_db)) -> AccountResponse:
    try:
        return DepositService(session).deposit(account_id, request.amount_paise)
    except AccountNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
