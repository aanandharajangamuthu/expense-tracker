
from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.account import Account
from app.models.transaction import Transaction


REPORT_TIMEZONE = ZoneInfo("Asia/Kolkata")


def get_monthly_summary(
    db: Session,
    user_id: int,
    month: int,
    year: int,
):
    # Calculate the beginning and end of the requested month.
    start_date = datetime(
        year, month, 1, tzinfo=REPORT_TIMEZONE
    )

    if month == 12:
        end_date = datetime(
            year + 1, 1, 1, tzinfo=REPORT_TIMEZONE
        )
    else:
        end_date = datetime(
            year, month + 1, 1, tzinfo=REPORT_TIMEZONE
        )

    income_amount = func.coalesce(
        func.sum(
            case(
                (
                    Transaction.transaction_type == "income",
                    Transaction.amount,
                ),
                else_=Decimal("0.00"),
            )
        ),
        Decimal("0.00"),
    )

    expense_amount = func.coalesce(
        func.sum(
            case(
                (
                    Transaction.transaction_type == "expense",
                    Transaction.amount,
                ),
                else_=Decimal("0.00"),
            )
        ),
        Decimal("0.00"),
    )

    statement = (
        select(
            Account.currency.label("currency"),
            income_amount.label("total_income"),
            expense_amount.label("total_expenses"),
            func.count(Transaction.id).label("transaction_count"),
        )
        .join(
            Account,
            Transaction.account_id == Account.id,
        )
        .where(
            Transaction.user_id == user_id,
            Transaction.transaction_date >= start_date,
            Transaction.transaction_date < end_date,
        )
        .group_by(Account.currency)
        .order_by(Account.currency)
    )

    rows = db.execute(statement).all()

    summaries = []

    for row in rows:
        total_income = row.total_income or Decimal("0.00")
        total_expenses = row.total_expenses or Decimal("0.00")

        summaries.append(
            {
                "currency": row.currency,
                "total_income": total_income,
                "total_expenses": total_expenses,
                "net_savings": total_income - total_expenses,
                "transaction_count": row.transaction_count,
            }
        )

    return {
        "month": month,
        "year": year,
        "summaries": summaries,
    }


from sqlalchemy import case, func, select
from decimal import Decimal

from app.models.account import Account
from app.models.transaction import Transaction


def get_account_balances(db: Session, user_id: int):
    income_amount = func.coalesce(
        func.sum(
            case(
                (
                    Transaction.transaction_type == "income",
                    Transaction.amount,
                ),
                else_=Decimal("0.00"),
            )
        ),
        Decimal("0.00"),
    )

    expense_amount = func.coalesce(
        func.sum(
            case(
                (
                    Transaction.transaction_type == "expense",
                    Transaction.amount,
                ),
                else_=Decimal("0.00"),
            )
        ),
        Decimal("0.00"),
    )

    statement = (
        select(
            Account.id.label("account_id"),
            Account.name.label("account_name"),
            Account.account_type.label("account_type"),
            Account.currency.label("currency"),
            Account.opening_balance.label("opening_balance"),
            income_amount.label("total_income"),
            expense_amount.label("total_expenses"),
        )
        .outerjoin(
            Transaction,
            (Transaction.account_id == Account.id)
            & (Transaction.user_id == user_id),
        )
        .where(Account.user_id == user_id)
        .group_by(Account.id)
        .order_by(Account.id)
    )

    rows = db.execute(statement).all()

    accounts = []

    for row in rows:
        opening_balance = row.opening_balance or Decimal("0.00")
        total_income = row.total_income or Decimal("0.00")
        total_expenses = row.total_expenses or Decimal("0.00")

        accounts.append(
            {
                "account_id": row.account_id,
                "account_name": row.account_name,
                "account_type": row.account_type,
                "currency": row.currency,
                "opening_balance": opening_balance,
                "total_income": total_income,
                "total_expenses": total_expenses,
                "current_balance": (
                    opening_balance + total_income - total_expenses
                ),
            }
        )

    return {"accounts": accounts}