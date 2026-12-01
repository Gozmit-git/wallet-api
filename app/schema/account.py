import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.schema.base import Base, DATABASE_SCHEMA

if TYPE_CHECKING:
    from app.schema.deposit import WalletDeposit
    from app.schema.transfer import WalletTransfer


class Account(Base):
    __tablename__ = "accounts"
    __table_args__ = {"schema": DATABASE_SCHEMA}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    balance_paise: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )

    deposits: Mapped[list["WalletDeposit"]] = relationship(back_populates="account")
    sent_transfers: Mapped[list["WalletTransfer"]] = relationship(
        back_populates="source_account", foreign_keys="WalletTransfer.source_account_id"
    )
    received_transfers: Mapped[list["WalletTransfer"]] = relationship(
        back_populates="destination_account", foreign_keys="WalletTransfer.destination_account_id"
    )
