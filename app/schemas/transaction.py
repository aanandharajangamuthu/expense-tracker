from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


TransactionType = Literal["income", "expense"]


class TransactionCreate(BaseModel):
    account_id: int = Field(gt=0)
    category_id: int = Field(gt=0)

    transaction_type: TransactionType

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    description: str | None = Field(
        default=None,
        max_length=500
    )

    transaction_date: datetime


class TransactionUpdate(BaseModel):
    account_id: int | None = Field(default=None, gt=0)
    category_id: int | None = Field(default=None, gt=0)

    transaction_type: TransactionType | None = None

    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    description: str | None = Field(
        default=None,
        max_length=500
    )

    transaction_date: datetime | None = None


class TransactionResponse(BaseModel):
    id: int
    user_id: int
    account_id: int
    category_id: int
    transaction_type: str
    amount: Decimal
    description: str | None
    transaction_date: datetime
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TransactionListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[TransactionResponse]