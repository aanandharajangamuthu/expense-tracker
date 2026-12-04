from app.schemas.recurring_transaction import (
    RecurringTransactionCreate,
)

data = RecurringTransactionCreate(
    account_id=1,
    category_id=2,
    amount="1500.00",
    transaction_type="expense",
    frequency="monthly",
    start_date="2026-12-05T09:00:00+05:30",
    end_date="2027-12-05T09:00:00+05:30",
)

print(data)
print("Recurring transaction schema validation successful!")