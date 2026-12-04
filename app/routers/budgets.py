from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User

from app.schemas.budget import (
    BudgetCreate,
    BudgetUpdate,
    BudgetResponse,
    BudgetUtilizationResponse,
)

from app.services.budget_service import (
    create_budget,
    get_user_budgets,
    get_budget_by_id,
    update_budget,
    delete_budget,
    get_budget_utilization,
    InvalidBudgetCategoryError,
    DuplicateBudgetError,
)


router = APIRouter(
    prefix="/budgets",
    tags=["Budgets"]
)

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post(
    "/",
    response_model=BudgetResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_budget(
    budget_data: BudgetCreate,
    db: DbSession,
    current_user: CurrentUser
):
    try:
        return create_budget(
            db,
            budget_data,
            current_user.id
        )
    except InvalidBudgetCategoryError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        ) from exc
    except DuplicateBudgetError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Budget already exists for this category and month"
        ) from None


@router.get(
    "/",
    response_model=list[BudgetResponse]
)
def list_budgets(
    db: DbSession,
    current_user: CurrentUser
):
    return get_user_budgets(db, current_user.id)


@router.get(
    "/{budget_id}",
    response_model=BudgetResponse
)
def get_budget(
    budget_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    budget = get_budget_by_id(
        db,
        budget_id,
        current_user.id
    )

    if budget is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found"
        )

    return budget


@router.put(
    "/{budget_id}",
    response_model=BudgetResponse
)
def edit_budget(
    budget_id: int,
    budget_data: BudgetUpdate,
    db: DbSession,
    current_user: CurrentUser
):
    budget = get_budget_by_id(
        db,
        budget_id,
        current_user.id
    )

    if budget is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found"
        )

    try:
        return update_budget(db, budget, budget_data)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc)
        ) from exc


@router.delete(
    "/{budget_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_budget(
    budget_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    budget = get_budget_by_id(
        db,
        budget_id,
        current_user.id
    )

    if budget is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found"
        )

    delete_budget(db, budget)


@router.get(
    "/{budget_id}/utilization",
    response_model=BudgetUtilizationResponse
)
def budget_utilization(
    budget_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    budget = get_budget_by_id(
        db,
        budget_id,
        current_user.id
    )

    if budget is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found"
        )

    return get_budget_utilization(db, budget)