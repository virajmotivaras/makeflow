from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.modules.assignments.models import Assignment
from app.modules.orders.models import Order
from app.services.assignment_service import reassign_order
from app.shared.serializers import serialize_assignment

router = APIRouter(prefix="/assignments", tags=["assignments"])


@router.get("")
def list_assignments(unit_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(Assignment).order_by(Assignment.id.desc())
    if unit_id:
        query = query.filter(Assignment.unit_id == unit_id)
    return [serialize_assignment(assignment) for assignment in query.all()]


@router.post("/{assignment_id}/accept")
def accept_assignment(assignment_id: int, db: Session = Depends(get_db)):
    assignment = db.get(Assignment, assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if assignment.status != "pending":
        raise HTTPException(status_code=409, detail="Assignment is not pending")

    order = db.get(Order, assignment.order_id)
    assignment.status = "accepted"
    assignment.accepted_at = datetime.utcnow()
    order.status = "accepted"
    db.commit()
    return serialize_assignment(assignment)


@router.post("/{assignment_id}/reject")
def reject_assignment(assignment_id: int, db: Session = Depends(get_db)):
    assignment = db.get(Assignment, assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if assignment.status != "pending":
        raise HTTPException(status_code=409, detail="Assignment is not pending")

    assignment.status = "rejected"
    assignment.rejected_at = datetime.utcnow()
    db.commit()

    next_assignment = reassign_order(db, assignment.order_id, excluded_unit_ids=[assignment.unit_id])
    return serialize_assignment(next_assignment)
