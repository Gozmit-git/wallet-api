from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.entities.account_entity import AccountResponse
from app.services.create_account_service import CreateAccountService

router = APIRouter(tags=["accounts"])


@router.post("/accounts", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_account(session: Session = Depends(get_db)) -> AccountResponse:
    return CreateAccountService(session).create()
