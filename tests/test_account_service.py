from contextlib import nullcontext
from types import SimpleNamespace
import unittest
from uuid import uuid4

from app.services.insufficient_funds_error import InsufficientFundsError
from app.services.transfer_service import TransferService


class FakeSession:
    def begin(self):
        return nullcontext()

    def flush(self):
        pass


class FakeAccounts:
    def __init__(self, accounts):
        self.accounts = accounts

    def get_locked(self, account_id):
        return self.accounts.get(account_id)


class FakeTransfers:
    def create(self, source_account_id, destination_account_id, amount_paise):
        return SimpleNamespace(
            id=uuid4(),
            source_account_id=source_account_id,
            destination_account_id=destination_account_id,
            amount_paise=amount_paise,
        )


class FakeIdempotency:
    def __init__(self):
        self.responses = {}
        self.current_key = None

    def acquire(self, key, operation, request):
        request_key = (operation, tuple(sorted(request.items())))
        if key in self.responses:
            return self.responses[key]
        self.current_key = key
        return None

    def complete(self, response):
        self.responses[self.current_key] = response


def service_with(source_balance: int, destination_balance: int = 0):
    source_id, destination_id = uuid4(), uuid4()
    accounts = {
        source_id: SimpleNamespace(id=source_id, balance_paise=source_balance),
        destination_id: SimpleNamespace(id=destination_id, balance_paise=destination_balance),
    }
    service = TransferService(FakeSession())
    service.accounts = FakeAccounts(accounts)
    service.transfers = FakeTransfers()
    service.idempotency = FakeIdempotency()
    return service, accounts, source_id, destination_id


class TransferServiceTests(unittest.TestCase):
    def test_transfer_moves_money_between_accounts(self):
        service, accounts, source_id, destination_id = service_with(500, 25)

        transfer = service.transfer(source_id, destination_id, 200, "transfer-1")

        self.assertEqual(transfer["amount_paise"], 200)
        self.assertEqual(accounts[source_id].balance_paise, 300)
        self.assertEqual(accounts[destination_id].balance_paise, 225)


    def test_transfer_is_refused_when_balance_is_insufficient(self):
        service, accounts, source_id, destination_id = service_with(199, 25)

        with self.assertRaises(InsufficientFundsError):
            service.transfer(source_id, destination_id, 200, "transfer-1")

        self.assertEqual(accounts[source_id].balance_paise, 199)
        self.assertEqual(accounts[destination_id].balance_paise, 25)

    def test_repeating_an_idempotency_key_does_not_transfer_twice(self):
        service, accounts, source_id, destination_id = service_with(500)

        first = service.transfer(source_id, destination_id, 200, "transfer-1")
        repeated = service.transfer(source_id, destination_id, 200, "transfer-1")

        self.assertEqual(repeated, first)
        self.assertEqual(accounts[source_id].balance_paise, 300)
        self.assertEqual(accounts[destination_id].balance_paise, 200)
