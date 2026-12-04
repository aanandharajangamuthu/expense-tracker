
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.recurring_transaction import (
    RecurringTransactionCreate,
    RecurringTransactionUpdate,
    RecurringTransactionResponse,
)
from app.services.recurring_transaction_service import (
    InvalidRecurringTransactionReferenceError,
    RecurringTransactionNotFoundError,
    create_recurring_transaction,
    get_user_recurring_transactions,
    get_recurring_transaction_by_id,
    update_recurring_transaction,
    deactivate_recurring_transaction,
)

router = APIRouter(
    prefix="/recurring-transactions",
    tags=["Recurring Transactions"],
)


@router.post(
    "/",
    response_model=RecurringTransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_recurring(
    data: RecurringTransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_recurring_transaction(
            db, current_user.id, data
        )
    except InvalidRecurringTransactionReferenceError as exc:
        raise HTTPException(
            status_code=400, detail=str(exc)
        )


@router.get(
    "/",
    response_model=list[RecurringTransactionResponse],
)
def list_recurring(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_recurring_transactions(
        db, current_user.id
    )


@router.get(
    "/{recurring_id}",
    response_model=RecurringTransactionResponse,
)
def get_recurring(
    recurring_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return get_recurring_transaction_by_id(
            db, current_user.id, recurring_id
        )
    except RecurringTransactionNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Recurring transaction not found",
        )


@router.patch(
    "/{recurring_id}",
    response_model=RecurringTransactionResponse,
)
def update_recurring(
    recurring_id: int,
    data: RecurringTransactionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return update_recurring_transaction(
            db, current_user.id, recurring_id, data
        )
    except RecurringTransactionNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Recurring transaction not found",
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=422, detail=str(exc)
        )


@router.patch(
    "/{recurring_id}/deactivate",
    response_model=RecurringTransactionResponse,
)
def deactivate_recurring(
    recurring_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return deactivate_recurring_transaction(
            db, current_user.id, recurring_id
        )
    except RecurringTransactionNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Recurring transaction not found",
        )
