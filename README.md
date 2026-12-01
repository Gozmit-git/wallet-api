# Wallet API

Balances and amounts are integer paise. The service exposes:

- `POST /accounts` — create an account with a zero balance.
- `GET /accounts/{account_id}` — get its balance.
- `POST /accounts/{account_id}/deposits` with `{"amount_paise": 500}` — deposit funds.
- `POST /transfers` with `{"source_account_id": "...", "destination_account_id": "...", "amount_paise": 500}` — transfer funds.

Transfers are transactional: both accounts are locked in a consistent order, the debit is checked before either balance changes, and the transfer record is written in the same transaction. Insufficient funds returns `409`.

Every state-changing request requires an `Idempotency-Key` HTTP header. Repeating the same request with the same key returns its original response without creating another account, deposit, or transfer. A key reused with a different request returns `409`.

## Run

Create the `safeAi` schema and apply `app/DDL/create_tables.sql` to PostgreSQL, then:

```bash
pip install -r requirements.txt
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/postgres uvicorn main:app --reload
python -m unittest discover -s tests
```

If the original tables already exist, apply `app/DDL/add_idempotency_keys.sql` before starting the API.
