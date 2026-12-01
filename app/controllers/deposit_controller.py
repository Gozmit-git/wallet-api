from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.entities.account_entity import AccountResponse, DepositRequest
from app.services.account_not_found_error import AccountNotFoundError
from app.services.deposit_service import DepositService
from app.services.idempotency_key_reuse_error import IdempotencyKeyReuseError

router = APIRouter(tags=["accounts"])


@router.post("/accounts/{account_id}/deposits", response_model=AccountResponse)
def deposit(
    account_id: UUID,
    request: DepositRequest,
    session: Session = Depends(get_db),
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=255),
) -> AccountResponse:
    try:
        return DepositService(session).deposit(account_id, request.amount_paise, idempotency_key)
    except AccountNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    except IdempotencyKeyReuseError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Idempotency-Key has already been used for a different request",
        )
