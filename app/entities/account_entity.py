from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    balance_paise: int


class DepositRequest(BaseModel):
    amount_paise: int = Field(gt=0)
    amount_paise: int
