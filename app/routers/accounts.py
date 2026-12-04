
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.account import (
    AccountCreate,
    AccountUpdate,
    AccountResponse
)
from app.services.account_service import (
    create_account,
    get_user_accounts,
    get_account_by_id,
    update_account,
    delete_account
)


router = APIRouter(
    prefix="/accounts",
    tags=["Accounts"]
)


DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


# Create account
@router.post(
    "/",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_account(
    account_data: AccountCreate,
    db: DbSession,
    current_user: CurrentUser
):
    return create_account(
        db,
        account_data,
        current_user.id
    )


# Get all accounts belonging to logged-in user
@router.get(
    "/",
    response_model=list[AccountResponse]
)
def list_accounts(
    db: DbSession,
    current_user: CurrentUser
):
    return get_user_accounts(db, current_user.id)


# Get account by ID
@router.get(
    "/{account_id}",
    response_model=AccountResponse
)
def get_account(
    account_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    account = get_account_by_id(
        db,
        account_id,
        current_user.id
    )

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )

    return account


# Update account
@router.put(
    "/{account_id}",
    response_model=AccountResponse
)
def edit_account(
    account_id: int,
    account_data: AccountUpdate,
    db: DbSession,
    current_user: CurrentUser
):
    account = get_account_by_id(
        db,
        account_id,
        current_user.id
    )

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )

    try:
        return update_account(db, account, account_data)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc)
        ) from exc


# Delete account
@router.delete(
    "/{account_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_account(
    account_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    account = get_account_by_id(
        db,
        account_id,
        current_user.id
    )

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )

    delete_account(db, account)
