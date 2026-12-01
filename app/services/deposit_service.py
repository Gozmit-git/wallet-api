from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.account_repository import AccountRepository
from app.repositories.deposit_repository import DepositRepository
from app.services.account_not_found_error import AccountNotFoundError
from app.services.idempotency_service import IdempotencyService


class DepositService:
    def __init__(self, session: Session):
        self.session = session
        self.accounts = AccountRepository(session)
        self.deposits = DepositRepository(session)
        self.idempotency = IdempotencyService(session)

    def deposit(
        self, account_id: UUID, amount_paise: int, idempotency_key: str
    ) -> dict[str, str | int]:
        with self.session.begin():
            cached_response = self.idempotency.acquire(
                idempotency_key,
                "deposit",
                {"account_id": str(account_id), "amount_paise": amount_paise},
            )
            if cached_response is not None:
                return cached_response
            account = self.accounts.get_locked(account_id)
            if account is None:
                raise AccountNotFoundError
            account.balance_paise += amount_paise
            self.deposits.create(account.id, amount_paise)
            self.session.flush()
            response = {"id": str(account.id), "balance_paise": account.balance_paise}
            self.idempotency.complete(response)
            return response
