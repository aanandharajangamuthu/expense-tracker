
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class RecurringTransactionOccurrence(Base):
    __tablename__ = "recurring_transaction_occurrences"

    __table_args__ = (
        UniqueConstraint(
            "recurring_transaction_id",
            "scheduled_for",
            name="uq_recurring_schedule_date",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    recurring_transaction_id: Mapped[int] = mapped_column(
        ForeignKey(
            "recurring_transactions.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    transaction_id: Mapped[int] = mapped_column(
        ForeignKey(
            "transactions.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        unique=True,
    )

    scheduled_for: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
