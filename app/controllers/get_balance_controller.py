from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.entities.account_entity import AccountResponse
from app.services.account_not_found_error import AccountNotFoundError
from app.services.get_balance_service import GetBalanceService

router = APIRouter(tags=["accounts"])


@router.get("/accounts/{account_id}", response_model=AccountResponse)
def get_balance(account_id: UUID, session: Session = Depends(get_db)) -> AccountResponse:
    try:
        return GetBalanceService(session).get(account_id)
    except AccountNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
