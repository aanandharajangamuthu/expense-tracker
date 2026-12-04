
from decimal import Decimal

from pydantic import BaseModel, Field



class CurrencyMonthlySummary(BaseModel):
    currency: str

    total_income: Decimal
    total_expenses: Decimal
    net_savings: Decimal

    transaction_count: int


class MonthlySummaryResponse(BaseModel):
    month: int = Field(ge=1, le=12)
    year: int = Field(ge=2000)

    summaries: list[CurrencyMonthlySummary]

class AccountBalanceItem(BaseModel):
    account_id: int
    account_name: str
    account_type: str
    currency: str
    opening_balance: Decimal
    total_income: Decimal
    total_expenses: Decimal
    current_balance: Decimal

class AccountBalanceResponse(BaseModel):
    accounts: list[AccountBalanceItem]