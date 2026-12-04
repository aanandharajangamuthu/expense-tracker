
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


RecurrenceFrequency = Literal["daily", "weekly", "monthly"]
TransactionType = Literal["income", "expense"]


class RecurringTransactionCreate(BaseModel):
    account_id: int = Field(gt=0)
    category_id: int = Field(gt=0)

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    transaction_type: TransactionType
    frequency: RecurrenceFrequency

    start_date: datetime
    end_date: datetime | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date.tzinfo is None:
            raise ValueError("start_date must include a timezone")

        if self.end_date is not None:
            if self.end_date.tzinfo is None:
                raise ValueError("end_date must include a timezone")

            if self.end_date < self.start_date:
                raise ValueError(
                    "end_date must be greater than or equal to start_date"
                )

        return self


class RecurringTransactionUpdate(BaseModel):
    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    frequency: RecurrenceFrequency | None = None
    end_date: datetime | None = None
    is_active: bool | None = None


class RecurringTransactionResponse(BaseModel):
    id: int
    user_id: int
    account_id: int
    category_id: int
    amount: Decimal
    transaction_type: str
    frequency: str
    start_date: datetime
    next_run_date: datetime
    end_date: datetime | None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
