from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.entities.account_entity import AccountResponse
from app.services.create_account_service import CreateAccountService
from app.services.idempotency_key_reuse_error import IdempotencyKeyReuseError

router = APIRouter(tags=["accounts"])


@router.post("/accounts", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_account(
    session: Session = Depends(get_db),
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=255),
) -> AccountResponse:
    try:
        return CreateAccountService(session).create(idempotency_key)
    except IdempotencyKeyReuseError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Idempotency-Key has already been used for a different request",
        )
