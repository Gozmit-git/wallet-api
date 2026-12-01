from sqlalchemy.orm import Session

from app.repositories.account_repository import AccountRepository
from app.schema import Account


class CreateAccountService:
    def __init__(self, session: Session):
        self.session = session
        self.accounts = AccountRepository(session)

    def create(self) -> Account:
        with self.session.begin():
            return self.accounts.create()
