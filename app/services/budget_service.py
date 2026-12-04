from decimal import Decimal

from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.budget import Budget
from app.models.category import Category
from app.models.transaction import Transaction
from app.schemas.budget import BudgetCreate, BudgetUpdate


class InvalidBudgetCategoryError(Exception):
    pass


class DuplicateBudgetError(Exception):
    pass


def validate_expense_category(
    db: Session,
    user_id: int,
    category_id: int
):
    category = db.scalar(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == user_id
        )
    )

    if category is None:
        raise InvalidBudgetCategoryError(
            "Category not found"
        )

    if category.category_type != "expense":
        raise InvalidBudgetCategoryError(
            "Budgets can only be created for expense categories"
        )


def create_budget(
    db: Session,
    budget_data: BudgetCreate,
    user_id: int
) -> Budget:

    validate_expense_category(
        db,
        user_id,
        budget_data.category_id
    )

    new_budget = Budget(
        user_id=user_id,
        category_id=budget_data.category_id,
        amount=budget_data.amount,
        month=budget_data.month,
        year=budget_data.year
    )

    db.add(new_budget)

    try:
        db.commit()
        db.refresh(new_budget)
    except IntegrityError:
        db.rollback()
        raise DuplicateBudgetError from None

    return new_budget


def get_user_budgets(
    db: Session,
    user_id: int
) -> list[Budget]:

    statement = (
        select(Budget)
        .where(Budget.user_id == user_id)
        .order_by(Budget.year.desc(), Budget.month.desc())
    )

    return list(db.scalars(statement).all())


def get_budget_by_id(
    db: Session,
    budget_id: int,
    user_id: int
) -> Budget | None:

    statement = select(Budget).where(
        Budget.id == budget_id,
        Budget.user_id == user_id
    )

    return db.scalar(statement)


def update_budget(
    db: Session,
    budget: Budget,
    budget_data: BudgetUpdate
) -> Budget:

    update_data = budget_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if not update_data:
        raise ValueError(
            "At least one field must be provided"
        )

    for field, value in update_data.items():
        setattr(budget, field, value)

    db.commit()
    db.refresh(budget)

    return budget


def delete_budget(
    db: Session,
    budget: Budget
) -> None:

    db.delete(budget)
    db.commit()


def get_budget_utilization(
    db: Session,
    budget: Budget
) -> dict:

    total_spent = db.scalar(
        select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.user_id == budget.user_id,
            Transaction.category_id == budget.category_id,
            Transaction.transaction_type == "expense",
            func.extract("month", Transaction.transaction_date) == budget.month,
            func.extract("year", Transaction.transaction_date) == budget.year
        )
    )

    total_spent = Decimal(str(total_spent))
    remaining = budget.amount - total_spent

    utilization = (
        float((total_spent / budget.amount) * 100)
        if budget.amount > 0
        else 0.0
    )

    return {
        "budget_id": budget.id,
        "category_id": budget.category_id,
        "month": budget.month,
        "year": budget.year,
        "budget_amount": budget.amount,
        "total_spent": total_spent,
        "remaining_amount": remaining,
        "utilization_percentage": round(utilization, 2),
        "is_exceeded": total_spent > budget.amount
    }