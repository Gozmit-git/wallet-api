from sqlalchemy.orm import Session

from app.repositories.account_repository import AccountRepository
from app.services.idempotency_service import IdempotencyService


class CreateAccountService:
    def __init__(self, session: Session):
        self.session = session
        self.accounts = AccountRepository(session)
        self.idempotency = IdempotencyService(session)

    def create(self, idempotency_key: str) -> dict[str, str | int]:
        with self.session.begin():
            cached_response = self.idempotency.acquire(idempotency_key, "create_account", {})
            if cached_response is not None:
                return cached_response
            account = self.accounts.create()
            response = {"id": str(account.id), "balance_paise": account.balance_paise}
            self.idempotency.complete(response)
            return response
