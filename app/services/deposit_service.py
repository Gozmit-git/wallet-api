from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.account_repository import AccountRepository
from app.repositories.deposit_repository import DepositRepository
from app.schema import Account
from app.services.account_not_found_error import AccountNotFoundError


class DepositService:
    def __init__(self, session: Session):
        self.session = session
        self.accounts = AccountRepository(session)
        self.deposits = DepositRepository(session)

    def deposit(self, account_id: UUID, amount_paise: int) -> Account:
        with self.session.begin():
            account = self.accounts.get_locked(account_id)
            if account is None:
                raise AccountNotFoundError
            account.balance_paise += amount_paise
            self.deposits.create(account.id, amount_paise)
            self.session.flush()
            return account
