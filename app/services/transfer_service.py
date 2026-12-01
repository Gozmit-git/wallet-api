from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.account_repository import AccountRepository
from app.repositories.transfer_repository import TransferRepository
from app.services.account_not_found_error import AccountNotFoundError
from app.services.idempotency_service import IdempotencyService
from app.services.insufficient_funds_error import InsufficientFundsError
from app.services.same_account_transfer_error import SameAccountTransferError


class TransferService:
    def __init__(self, session: Session):
        self.session = session
        self.accounts = AccountRepository(session)
        self.transfers = TransferRepository(session)
        self.idempotency = IdempotencyService(session)

    def transfer(
        self,
        source_account_id: UUID,
        destination_account_id: UUID,
        amount_paise: int,
        idempotency_key: str,
    ) -> dict[str, str | int]:
        if source_account_id == destination_account_id:
            raise SameAccountTransferError

        # A stable locking order prevents deadlocks in opposite-direction transfers.
        first_id, second_id = sorted((source_account_id, destination_account_id), key=str)
        with self.session.begin():
            cached_response = self.idempotency.acquire(
                idempotency_key,
                "transfer",
                {
                    "source_account_id": str(source_account_id),
                    "destination_account_id": str(destination_account_id),
                    "amount_paise": amount_paise,
                },
            )
            if cached_response is not None:
                return cached_response
            first = self.accounts.get_locked(first_id)
            second = self.accounts.get_locked(second_id)
            if first is None or second is None:
                raise AccountNotFoundError

            source = first if first.id == source_account_id else second
            destination = second if source is first else first
            if source.balance_paise < amount_paise:
                raise InsufficientFundsError

            source.balance_paise -= amount_paise
            destination.balance_paise += amount_paise
            transfer = self.transfers.create(source.id, destination.id, amount_paise)
            response = {
                "id": str(transfer.id),
                "source_account_id": str(transfer.source_account_id),
                "destination_account_id": str(transfer.destination_account_id),
                "amount_paise": transfer.amount_paise,
            }
            self.idempotency.complete(response)
            return response
