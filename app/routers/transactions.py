from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.transaction import (
    TransactionCreate,
    TransactionUpdate,
    TransactionResponse,
    TransactionListResponse
)
from app.services.transaction_service import (
    create_transaction,
    get_user_transactions,
    get_transaction_by_id,
    update_transaction,
    delete_transaction,
    InvalidTransactionReferenceError,
)

from datetime import datetime
from typing import Literal

from fastapi import Query

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post(
    "/",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_transaction(
    transaction_data: TransactionCreate,
    db: DbSession,
    current_user: CurrentUser
):
    try:
        return create_transaction(
            db,
            transaction_data,
            current_user.id
        )
    except InvalidTransactionReferenceError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        ) from exc


@router.get(
    "/",
    response_model=TransactionListResponse
)
def list_transactions(
    db: DbSession,
    current_user: CurrentUser,

    transaction_type: Literal["income", "expense"] | None = None,
    account_id: int | None = Query(default=None, gt=0),
    category_id: int | None = Query(default=None, gt=0),

    start_date: datetime | None = None,
    end_date: datetime | None = None,

    search: str | None = Query(default=None, max_length=100),

    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),

    sort_by: Literal[
        "transaction_date", "amount", "created_at"
    ] = "transaction_date",

    sort_order: Literal["asc", "desc"] = "desc",
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="start_date cannot be after end_date"
        )

    return get_user_transactions(
        db=db,
        user_id=current_user.id,
        transaction_type=transaction_type,
        account_id=account_id,
        category_id=category_id,
        start_date=start_date,
        end_date=end_date,
        search=search,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.get(
    "/{transaction_id}",
    response_model=TransactionResponse
)
def get_transaction(
    transaction_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    transaction = get_transaction_by_id(
        db,
        transaction_id,
        current_user.id
    )

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    return transaction


@router.put(
    "/{transaction_id}",
    response_model=TransactionResponse
)
def edit_transaction(
    transaction_id: int,
    transaction_data: TransactionUpdate,
    db: DbSession,
    current_user: CurrentUser
):
    transaction = get_transaction_by_id(
        db,
        transaction_id,
        current_user.id
    )

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    try:
        return update_transaction(
            db,
            transaction,
            transaction_data
        )
    except InvalidTransactionReferenceError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc)
        ) from exc


@router.delete(
    "/{transaction_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_transaction(
    transaction_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    transaction = get_transaction_by_id(
        db,
        transaction_id,
        current_user.id
    )

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    delete_transaction(db, transaction)