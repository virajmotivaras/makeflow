import time
from datetime import datetime, timedelta

from app.database import SessionLocal
from app.modules.assignments.models import Assignment
from app.shared.constants import ASSIGNMENT_TIMEOUT_SECONDS
from app.services.assignment_service import reassign_order


def expire_pending_assignments():
    db = SessionLocal()
    try:
        cutoff = datetime.utcnow() - timedelta(seconds=ASSIGNMENT_TIMEOUT_SECONDS)
        expired = (
            db.query(Assignment)
            .filter(Assignment.status == "pending", Assignment.assigned_at < cutoff)
            .all()
        )
        for assignment in expired:
            assignment.status = "timed_out"
            db.commit()
            reassign_order(db, assignment.order_id, excluded_unit_ids=[assignment.unit_id])
    finally:
        db.close()


if __name__ == "__main__":
    while True:
        expire_pending_assignments()
        time.sleep(30)
