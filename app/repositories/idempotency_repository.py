from typing import Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.schema import IdempotencyKey


class IdempotencyRepository:
    def __init__(self, session: Session):
        self.session = session

    def reserve(self, key: str, operation: str, request_hash: str) -> tuple[IdempotencyKey, bool]:
        statement = (
            insert(IdempotencyKey)
            .values(key=key, operation=operation, request_hash=request_hash)
            .on_conflict_do_nothing(index_elements=["key", "operation"])
            .returning(IdempotencyKey.id)
        )
        record_id = self.session.scalar(statement)
        if record_id is not None:
            record = self.session.get(IdempotencyKey, record_id)
            assert record is not None
            return record, True

        statement = (
            select(IdempotencyKey)
            .where(IdempotencyKey.key == key, IdempotencyKey.operation == operation)
            .with_for_update()
        )
        record = self.session.scalar(statement)
        assert record is not None
        return record, False

    def save_response(self, record: IdempotencyKey, response_body: dict[str, Any]) -> None:
        record.response_body = response_body
