from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.services.report_service import get_monthly_summary


db: Session = SessionLocal()

try:
    result = get_monthly_summary(
        db=db,
        user_id=2,
        month=12,
        year=2026,
    )

    print("Monthly Summary:")
    print(result)

finally:
    db.close()