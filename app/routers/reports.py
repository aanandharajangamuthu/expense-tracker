
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.report import MonthlySummaryResponse
from app.services.report_service import get_monthly_summary
from app.schemas.report import AccountBalanceResponse
from app.services.report_service import get_account_balances


router = APIRouter(
    prefix="/reports",
    tags=["Dashboard & Reports"],
)


@router.get(
    "/monthly-summary",
    response_model=MonthlySummaryResponse,
)
def monthly_summary(
    month: int = Query(ge=1, le=12),
    year: int = Query(ge=2000, le=2100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_monthly_summary(
        db=db,
        user_id=current_user.id,
        month=month,
        year=year,
    )


@router.get(
    "/account-balances",
    response_model=AccountBalanceResponse,
)
def account_balances(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_account_balances(
        db=db,
        user_id=current_user.id,
    )