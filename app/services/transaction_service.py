from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.account import Account
from app.models.category import Category
from app.models.transaction import Transaction
from app.schemas.transaction import (
    TransactionCreate,
    TransactionUpdate,
)

from datetime import datetime

from sqlalchemy import func, asc, desc


class InvalidTransactionReferenceError(Exception):
    pass


def validate_transaction_references(
    db: Session,
    user_id: int,
    account_id: int,
    category_id: int,
    transaction_type: str,
):
    account = db.scalar(
        select(Account).where(
            Account.id == account_id,
            Account.user_id == user_id
        )
    )

    if account is None:
        raise InvalidTransactionReferenceError(
            "Invalid account"
        )

    category = db.scalar(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == user_id
        )
    )

    if category is None:
        raise InvalidTransactionReferenceError(
            "Invalid category"
        )

    if category.category_type != transaction_type:
        raise InvalidTransactionReferenceError(
            "Category type must match transaction type"
        )


def create_transaction(
    db: Session,
    transaction_data: TransactionCreate,
    user_id: int
) -> Transaction:

    validate_transaction_references(
        db,
        user_id,
        transaction_data.account_id,
        transaction_data.category_id,
        transaction_data.transaction_type
    )

    new_transaction = Transaction(
        user_id=user_id,
        account_id=transaction_data.account_id,
        category_id=transaction_data.category_id,
        transaction_type=transaction_data.transaction_type,
        amount=transaction_data.amount,
        description=transaction_data.description,
        transaction_date=transaction_data.transaction_date
    )

    db.add(new_transaction)
    db.commit()
    db.refresh(new_transaction)

    return new_transaction


def get_user_transactions(
    db: Session,
    user_id: int,
    transaction_type: str | None = None,
    account_id: int | None = None,
    category_id: int | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 10,
    sort_by: str = "transaction_date",
    sort_order: str = "desc",
):
    statement = select(Transaction).where(
        Transaction.user_id == user_id
    )

    if transaction_type:
        statement = statement.where(
            Transaction.transaction_type == transaction_type
        )

    if account_id:
        statement = statement.where(
            Transaction.account_id == account_id
        )

    if category_id:
        statement = statement.where(
            Transaction.category_id == category_id
        )

    if start_date:
        statement = statement.where(
            Transaction.transaction_date >= start_date
        )

    if end_date:
        statement = statement.where(
            Transaction.transaction_date <= end_date
        )

    if search:
        statement = statement.where(
            Transaction.description.ilike(f"%{search}%")
        )

    count_statement = select(func.count()).select_from(
        statement.subquery()
    )
    total = db.scalar(count_statement) or 0

    sort_columns = {
        "transaction_date": Transaction.transaction_date,
        "amount": Transaction.amount,
        "created_at": Transaction.created_at,
    }

    sort_column = sort_columns[sort_by]

    if sort_order == "asc":
        statement = statement.order_by(asc(sort_column))
    else:
        statement = statement.order_by(desc(sort_column))

    statement = statement.offset(
        (page - 1) * page_size
    ).limit(page_size)

    transactions = list(db.scalars(statement).all())

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": transactions,
    }


def get_transaction_by_id(
    db: Session,
    transaction_id: int,
    user_id: int
) -> Transaction | None:

    statement = select(Transaction).where(
        Transaction.id == transaction_id,
        Transaction.user_id == user_id
    )

    return db.scalar(statement)


def update_transaction(
    db: Session,
    transaction: Transaction,
    transaction_data: TransactionUpdate
) -> Transaction:

    update_data = transaction_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if not update_data:
        raise ValueError(
            "At least one field must be provided"
        )

    new_account_id = update_data.get(
        "account_id", transaction.account_id
    )

    new_category_id = update_data.get(
        "category_id", transaction.category_id
    )

    new_transaction_type = update_data.get(
        "transaction_type", transaction.transaction_type
    )

    validate_transaction_references(
        db,
        transaction.user_id,
        new_account_id,
        new_category_id,
        new_transaction_type
    )

    for field, value in update_data.items():
        setattr(transaction, field, value)

    db.commit()
    db.refresh(transaction)

    return transaction


def delete_transaction(
    db: Session,
    transaction: Transaction
) -> None:

    db.delete(transaction)
    db.commit()