from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
)
from app.services.category_service import (
    create_category,
    get_user_categories,
    get_category_by_id,
    update_category,
    delete_category,
    DuplicateCategoryError,
)

router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_category(
    category_data: CategoryCreate,
    db: DbSession,
    current_user: CurrentUser
):
    try:
        return create_category(db, category_data, current_user.id)
    except DuplicateCategoryError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists"
        ) from None


@router.get(
    "/",
    response_model=list[CategoryResponse]
)
def list_categories(
    db: DbSession,
    current_user: CurrentUser
):
    return get_user_categories(db, current_user.id)


@router.get(
    "/{category_id}",
    response_model=CategoryResponse
)
def get_category(
    category_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    category = get_category_by_id(
        db, category_id, current_user.id
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    return category


@router.put(
    "/{category_id}",
    response_model=CategoryResponse
)
def edit_category(
    category_id: int,
    category_data: CategoryUpdate,
    db: DbSession,
    current_user: CurrentUser
):
    category = get_category_by_id(
        db, category_id, current_user.id
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    try:
        return update_category(db, category, category_data)
    except DuplicateCategoryError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists"
        ) from None
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc)
        ) from exc


@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_category(
    category_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    category = get_category_by_id(
        db, category_id, current_user.id
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    delete_category(db, category)