from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.account_repository import AccountRepository
from app.schema import Account
from app.services.account_not_found_error import AccountNotFoundError


class GetBalanceService:
    def __init__(self, session: Session):
        self.accounts = AccountRepository(session)

    def get(self, account_id: UUID) -> Account:
        account = self.accounts.get(account_id)
        if account is None:
            raise AccountNotFoundError
        return account
