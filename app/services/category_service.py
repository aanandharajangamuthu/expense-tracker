from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


class DuplicateCategoryError(Exception):
    pass


def create_category(
    db: Session,
    category_data: CategoryCreate,
    user_id: int
) -> Category:

    new_category = Category(
        name=category_data.name,
        category_type=category_data.category_type,
        user_id=user_id
    )

    db.add(new_category)

    try:
        db.commit()
        db.refresh(new_category)
    except IntegrityError:
        db.rollback()
        raise DuplicateCategoryError from None

    return new_category


def get_user_categories(
    db: Session,
    user_id: int
) -> list[Category]:

    statement = (
        select(Category)
        .where(Category.user_id == user_id)
        .order_by(Category.id)
    )

    return list(db.scalars(statement).all())


def get_category_by_id(
    db: Session,
    category_id: int,
    user_id: int
) -> Category | None:

    statement = select(Category).where(
        Category.id == category_id,
        Category.user_id == user_id
    )

    return db.scalar(statement)


def update_category(
    db: Session,
    category: Category,
    category_data: CategoryUpdate
) -> Category:

    update_data = category_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if not update_data:
        raise ValueError("At least one field must be provided")

    for field, value in update_data.items():
        setattr(category, field, value)

    try:
        db.commit()
        db.refresh(category)
    except IntegrityError:
        db.rollback()
        raise DuplicateCategoryError from None

    return category


def delete_category(
    db: Session,
    category: Category
) -> None:

    db.delete(category)
    db.commit()