from decimal import Decimal
from pydantic import Field
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


AccountType = Literal[
    "cash",
    "savings",
    "current",
    "credit_card",
    "wallet"
]


class AccountCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)

    account_type: AccountType

    currency: str = Field(
        default="INR",
        pattern=r"^[A-Z]{3}$"
    )

    opening_balance: Decimal = Field(
    default=Decimal("0.00"),
    ge=0,
    max_digits=12,
    decimal_places=2,
    )


class AccountUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    account_type: AccountType | None = None

    currency: str | None = Field(
        default=None,
        pattern=r"^[A-Z]{3}$"
    )


class AccountResponse(BaseModel):
    id: int
    user_id: int
    name: str
    account_type: str
    currency: str
    created_at: datetime
    opening_balance: Decimal

    model_config = ConfigDict(from_attributes=True)
