from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TransferRequest(BaseModel):
    source_account_id: UUID
    destination_account_id: UUID
    amount_paise: int = Field(gt=0)


class TransferResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    source_account_id: UUID
    destination_account_id: UUID
    amount_paise: int
