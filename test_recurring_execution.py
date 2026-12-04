
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, func

from app.database.session import SessionLocal
from app.models.recurring_transaction import RecurringTransaction
from app.models.recurring_transaction_occurrence import (
    RecurringTransactionOccurrence,
)
from app.services.recurring_transaction_service import (
    process_due_recurring_transactions,
)

db = SessionLocal()

try:
    # Simulate December 5, 2026 at 9:00 AM IST.
    simulated_now = datetime(
        2026, 12, 5, 9, 0,
        tzinfo=timezone(timedelta(hours=5, minutes=30))
    )

    # First execution: should create one transaction.
    first_run = process_due_recurring_transactions(
        db, now=simulated_now
    )

    # Second execution: should not create a duplicate.
    second_run = process_due_recurring_transactions(
        db, now=simulated_now
    )

    schedule = db.scalar(
        select(RecurringTransaction).where(
            RecurringTransaction.id == 1
        )
    )

    occurrence_count = db.scalar(
        select(func.count())
        .select_from(RecurringTransactionOccurrence)
        .where(
            RecurringTransactionOccurrence.recurring_transaction_id == 1
        )
    )

    print("First run created:", first_run)
    print("Second run created:", second_run)
    print("Occurrence count:", occurrence_count)
    print("Next run date:", schedule.next_run_date)

finally:
    db.close()
