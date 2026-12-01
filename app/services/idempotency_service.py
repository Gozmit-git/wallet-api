import hashlib
import json
from typing import Any

from sqlalchemy.orm import Session

from app.repositories.idempotency_repository import IdempotencyRepository
from app.schema import IdempotencyKey
from app.services.idempotency_key_reuse_error import IdempotencyKeyReuseError


class IdempotencyService:
    def __init__(self, session: Session):
        self.repository = IdempotencyRepository(session)
        self.record: IdempotencyKey | None = None

    def acquire(self, key: str, operation: str, request: dict[str, Any]) -> dict[str, Any] | None:
        request_hash = self._hash(request)
        record, is_new = self.repository.reserve(key, operation, request_hash)
        if record.request_hash != request_hash:
            raise IdempotencyKeyReuseError
        if is_new:
            self.record = record
            return None
        if record.response_body is None:
            raise RuntimeError("Idempotency key is missing its completed response")
        return record.response_body

    def complete(self, response_body: dict[str, Any]) -> None:
        assert self.record is not None
        self.repository.save_response(self.record, response_body)

    @staticmethod
    def _hash(request: dict[str, Any]) -> str:
        payload = json.dumps(request, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(payload.encode()).hexdigest()
