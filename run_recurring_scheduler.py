
import logging
from datetime import datetime, timezone
from threading import Event

from apscheduler.schedulers.background import BackgroundScheduler

from app.database.session import SessionLocal
from app.services.recurring_transaction_service import (
    process_due_recurring_transactions,
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger(__name__)


def run_recurring_job():
    db = SessionLocal()

    try:
        count = process_due_recurring_transactions(db)

        logger.info(
            "Recurring scheduler completed. "
            "Transactions generated: %s",
            count,
        )

    except Exception:
        logger.exception("Recurring scheduler execution failed")

    finally:
        db.close()


scheduler = BackgroundScheduler(timezone="UTC")

scheduler.add_job(
    run_recurring_job,
    trigger="interval",
    minutes=1,
    id="recurring_transaction_job",
    max_instances=1,
    coalesce=True,
    next_run_time=datetime.now(timezone.utc),
)


if __name__ == "__main__":
    scheduler.start()

    logger.info("Recurring transaction scheduler started.")

    try:
        Event().wait()
    except KeyboardInterrupt:
        logger.info("Stopping recurring transaction scheduler.")
        scheduler.shutdown(wait=True)
