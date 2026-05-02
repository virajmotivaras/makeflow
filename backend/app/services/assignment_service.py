from sqlalchemy.orm import Session

from app.modules.assignments.models import Assignment
from app.modules.orders.models import Order
from app.services.routing_service import get_ranked_units


def assign_order(
    db: Session,
    order: Order,
    excluded_unit_ids: list[int] | None = None,
) -> Assignment | None:
    ranked_units = get_ranked_units(db, order, excluded_unit_ids=excluded_unit_ids)
    if not ranked_units:
        order.status = "awaiting_capacity"
        db.commit()
        return None

    unit, _distance = ranked_units[0]
    assignment = Assignment(order_id=order.id, unit_id=unit.id, status="pending")
    order.status = "assignment_requested"
    unit.current_load += 1
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


def reassign_order(
    db: Session,
    order_id: int,
    excluded_unit_ids: list[int] | None = None,
) -> Assignment | None:
    order = db.get(Order, order_id)
    if not order:
        return None
    return assign_order(db, order, excluded_unit_ids=excluded_unit_ids)
