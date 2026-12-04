import calendar
from datetime import datetime, timedelta, timezone

from sqlalchemy.exc import IntegrityError

from app.models.transaction import Transaction
from app.models.recurring_transaction_occurrence import (
    RecurringTransactionOccurrence,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.account import Account
from app.models.category import Category
from app.models.recurring_transaction import RecurringTransaction
from app.schemas.recurring_transaction import (
    RecurringTransactionCreate,
    RecurringTransactionUpdate,
)


class InvalidRecurringTransactionReferenceError(Exception):
    pass


class RecurringTransactionNotFoundError(Exception):
    pass


def validate_references(
    db: Session,
    user_id: int,
    account_id: int,
    category_id: int,
    transaction_type: str,
):
    account = db.scalar(
        select(Account).where(
            Account.id == account_id,
            Account.user_id == user_id,
        )
    )

    if not account:
        raise InvalidRecurringTransactionReferenceError(
            "Account not found or does not belong to this user"
        )

    category = db.scalar(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == user_id,
        )
    )

    if not category:
        raise InvalidRecurringTransactionReferenceError(
            "Category not found or does not belong to this user"
        )

    if category.category_type != transaction_type:
        raise InvalidRecurringTransactionReferenceError(
            "Category type must match transaction type"
        )


def create_recurring_transaction(
    db: Session,
    user_id: int,
    data: RecurringTransactionCreate,
) -> RecurringTransaction:

    validate_references(
        db=db,
        user_id=user_id,
        account_id=data.account_id,
        category_id=data.category_id,
        transaction_type=data.transaction_type,
    )

    recurring_transaction = RecurringTransaction(
        user_id=user_id,
        account_id=data.account_id,
        category_id=data.category_id,
        amount=data.amount,
        transaction_type=data.transaction_type,
        frequency=data.frequency,
        start_date=data.start_date,
        next_run_date=data.start_date,
        end_date=data.end_date,
        is_active=True,
    )

    db.add(recurring_transaction)
    db.commit()
    db.refresh(recurring_transaction)

    return recurring_transaction


def get_user_recurring_transactions(
    db: Session,
    user_id: int,
):
    statement = (
        select(RecurringTransaction)
        .where(RecurringTransaction.user_id == user_id)
        .order_by(RecurringTransaction.created_at.desc())
    )

    return db.scalars(statement).all()


def get_recurring_transaction_by_id(
    db: Session,
    user_id: int,
    recurring_id: int,
) -> RecurringTransaction:

    recurring_transaction = db.scalar(
        select(RecurringTransaction).where(
            RecurringTransaction.id == recurring_id,
            RecurringTransaction.user_id == user_id,
        )
    )

    if not recurring_transaction:
        raise RecurringTransactionNotFoundError

    return recurring_transaction


def update_recurring_transaction(
    db: Session,
    user_id: int,
    recurring_id: int,
    data: RecurringTransactionUpdate,
) -> RecurringTransaction:

    recurring_transaction = get_recurring_transaction_by_id(
        db, user_id, recurring_id
    )

    update_data = data.model_dump(
        exclude_unset=True,
        exclude_none=True,
    )

    if not update_data:
        raise ValueError("No fields provided for update")

    new_end_date = update_data.get(
        "end_date",
        recurring_transaction.end_date,
    )

    if (
        new_end_date is not None
        and new_end_date < recurring_transaction.start_date
    ):
        raise ValueError(
            "end_date must be greater than or equal to start_date"
        )

    for field, value in update_data.items():
        setattr(recurring_transaction, field, value)

    db.commit()
    db.refresh(recurring_transaction)

    return recurring_transaction


def deactivate_recurring_transaction(
    db: Session,
    user_id: int,
    recurring_id: int,
) -> RecurringTransaction:

    recurring_transaction = get_recurring_transaction_by_id(
        db, user_id, recurring_id
    )

    recurring_transaction.is_active = False

    db.commit()
    db.refresh(recurring_transaction)

    return recurring_transaction

def calculate_next_run_date(
    current_date: datetime,
    frequency: str,
    anchor_day: int,
) -> datetime:

    if frequency == "daily":
        return current_date + timedelta(days=1)

    if frequency == "weekly":
        return current_date + timedelta(days=7)

    if frequency == "monthly":
        if current_date.month == 12:
            next_year = current_date.year + 1
            next_month = 1
        else:
            next_year = current_date.year
            next_month = current_date.month + 1

        last_day = calendar.monthrange(
            next_year,
            next_month,
        )[1]

        next_day = min(anchor_day, last_day)

        return current_date.replace(
            year=next_year,
            month=next_month,
            day=next_day,
        )

    raise ValueError("Unsupported recurrence frequency")


def process_due_recurring_transactions(
    db: Session,
    now: datetime | None = None,
) -> int:

    if now is None:
        now = datetime.now(timezone.utc)

    if now.tzinfo is None:
        raise ValueError("now must include a timezone")

    due_schedule_ids = db.scalars(
        select(RecurringTransaction.id)
        .where(
            RecurringTransaction.is_active.is_(True),
            RecurringTransaction.next_run_date <= now,
        )
        .order_by(RecurringTransaction.next_run_date)
    ).all()

    processed_count = 0

    for schedule_id in due_schedule_ids:

        try:
            # Lock the schedule row to prevent concurrent processing.
            schedule = db.scalar(
                select(RecurringTransaction)
                .where(RecurringTransaction.id == schedule_id)
                .with_for_update()
            )

            if schedule is None or not schedule.is_active:
                db.rollback()
                continue

            while (
                schedule.is_active
                and schedule.next_run_date <= now
            ):
                scheduled_date = schedule.next_run_date

                # Do not generate transactions after the end date.
                if (
                    schedule.end_date is not None
                    and scheduled_date > schedule.end_date
                ):
                    schedule.is_active = False
                    db.commit()
                    break

                # Defensive check: has this occurrence already been created?
                existing_occurrence = db.scalar(
                    select(RecurringTransactionOccurrence).where(
                        RecurringTransactionOccurrence.recurring_transaction_id
                        == schedule.id,
                        RecurringTransactionOccurrence.scheduled_for
                        == scheduled_date,
                    )
                )

                next_date = calculate_next_run_date(
                    current_date=scheduled_date,
                    frequency=schedule.frequency,
                    anchor_day=schedule.start_date.day,
                )

                if existing_occurrence:
                    schedule.next_run_date = next_date

                    if (
                        schedule.end_date is not None
                        and next_date > schedule.end_date
                    ):
                        schedule.is_active = False

                    db.commit()
                    continue

                # Generate the actual income/expense transaction.
                transaction = Transaction(
                    user_id=schedule.user_id,
                    account_id=schedule.account_id,
                    category_id=schedule.category_id,
                    amount=schedule.amount,
                    transaction_type=schedule.transaction_type,
                    transaction_date=scheduled_date,
                    description="Automatically generated recurring transaction",
                )

                db.add(transaction)
                db.flush()

                # Record the occurrence for duplicate protection.
                occurrence = RecurringTransactionOccurrence(
                    recurring_transaction_id=schedule.id,
                    transaction_id=transaction.id,
                    scheduled_for=scheduled_date,
                )

                db.add(occurrence)

                # Advance the schedule.
                schedule.next_run_date = next_date

                if (
                    schedule.end_date is not None
                    and next_date > schedule.end_date
                ):
                    schedule.is_active = False

                # Transaction, occurrence and schedule update commit together.
                db.commit()

                processed_count += 1

        except Exception:
            db.rollback()
            raise

    return processed_count