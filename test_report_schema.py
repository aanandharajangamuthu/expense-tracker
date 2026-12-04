from decimal import Decimal

from app.schemas.report import (
    CurrencyMonthlySummary,
    MonthlySummaryResponse,
)

summary = CurrencyMonthlySummary(
    currency="INR",
    total_income=Decimal("50000.00"),
    total_expenses=Decimal("20000.00"),
    net_savings=Decimal("30000.00"),
    transaction_count=8,
)

response = MonthlySummaryResponse(
    month=12,
    year=2026,
    summaries=[summary],
)

print(response.model_dump())
print("Report schema validation successful!")