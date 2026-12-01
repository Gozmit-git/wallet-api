from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.schema import Account


class AccountRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(self) -> Account:
        account = Account()
        self.session.add(account)
        self.session.flush()
        return account

    def get(self, account_id: UUID) -> Account | None:
        return self.session.get(Account, account_id)

    def get_locked(self, account_id: UUID) -> Account | None:
        statement = select(Account).where(Account.id == account_id).with_for_update()
        return self.session.scalar(statement)
