from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.account import Account
from app.schemas.account import AccountCreate, AccountUpdate


def create_account(
    db: Session,
    account_data: AccountCreate,
    user_id: int
) -> Account:

    new_account = Account(
        name=account_data.name,
        account_type=account_data.account_type,
        currency=account_data.currency,
        user_id=user_id,
        opening_balance=account_data.opening_balance

    )

    db.add(new_account)
    db.commit()
    db.refresh(new_account)

    return new_account


def get_user_accounts(
    db: Session,
    user_id: int
) -> list[Account]:

    statement = (
        select(Account)
        .where(Account.user_id == user_id)
        .order_by(Account.id)
    )

    return list(db.scalars(statement).all())


def get_account_by_id(
    db: Session,
    account_id: int,
    user_id: int
) -> Account | None:

    statement = select(Account).where(
        Account.id == account_id,
        Account.user_id == user_id
    )

    return db.scalar(statement)


def update_account(
    db: Session,
    account: Account,
    account_data: AccountUpdate
) -> Account:

    update_data = account_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if not update_data:
        raise ValueError("At least one field must be provided")

    for field, value in update_data.items():
        setattr(account, field, value)

    db.commit()
    db.refresh(account)

    return account


def delete_account(
    db: Session,
    account: Account
) -> None:

    db.delete(account)
    db.commit()
