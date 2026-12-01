-- PostgreSQL schema. All monetary values are stored as integer paise.
CREATE SCHEMA IF NOT EXISTS "safeAi";

CREATE TABLE "safeAi".accounts (
    id UUID PRIMARY KEY,
    balance_paise BIGINT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT accounts_balance_non_negative CHECK (balance_paise >= 0)
);

CREATE TABLE "safeAi".idempotency_keys (
    id UUID PRIMARY KEY,
    key VARCHAR(255) NOT NULL,
    operation VARCHAR(100) NOT NULL,
    request_hash VARCHAR(64) NOT NULL,
    response_body JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT idempotency_keys_key_operation_key UNIQUE (key, operation)
);

CREATE TABLE  "safeAi".wallet_deposits (
    id UUID PRIMARY KEY,
    account_id UUID NOT NULL REFERENCES "safeAi".accounts(id),
    amount_paise BIGINT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT wallet_deposits_positive_amount CHECK (amount_paise > 0)
);

CREATE TABLE  "safeAi".wallet_transfers (
    id UUID PRIMARY KEY,
    source_account_id UUID NOT NULL REFERENCES "safeAi".accounts(id),
    destination_account_id UUID NOT NULL REFERENCES "safeAi".accounts(id),
    amount_paise BIGINT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT wallet_transfers_positive_amount CHECK (amount_paise > 0),
    CONSTRAINT wallet_transfers_distinct_accounts
        CHECK (source_account_id <> destination_account_id)
);

-- 4. Indexes
CREATE INDEX wallet_deposits_account_created_at_idx
    ON "safeAi".wallet_deposits (account_id, created_at DESC);

CREATE INDEX wallet_transfers_source_account_created_at_idx
    ON "safeAi".wallet_transfers (source_account_id, created_at DESC);

CREATE INDEX wallet_transfers_destination_account_created_at_idx
    ON "safeAi".wallet_transfers (destination_account_id, created_at DESC);
