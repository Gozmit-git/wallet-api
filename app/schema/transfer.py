import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.schema.base import Base, DATABASE_SCHEMA

if TYPE_CHECKING:
    from app.schema.account import Account


class WalletTransfer(Base):
    __tablename__ = "wallet_transfers"
    __table_args__ = {"schema": DATABASE_SCHEMA}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("safeAi.accounts.id"), nullable=False
    )
    destination_account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("safeAi.accounts.id"), nullable=False
    )
    amount_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )

    source_account: Mapped["Account"] = relationship(
        back_populates="sent_transfers", foreign_keys=[source_account_id]
    )
    destination_account: Mapped["Account"] = relationship(
        back_populates="received_transfers", foreign_keys=[destination_account_id]
    )
