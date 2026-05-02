from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.modules.assignments.models import Assignment
from app.modules.orders.models import Order
from app.modules.orders.schemas import OrderCreate
from app.modules.products.models import Product
from app.modules.production.models import StatusUpdate
from app.services.assignment_service import assign_order
from app.shared.serializers import (
    serialize_assignment,
    serialize_order,
    serialize_status_update,
)

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("")
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    product = db.get(Product, payload.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    order = Order(**payload.model_dump())
    db.add(order)
    db.commit()
    db.refresh(order)

    assignment = assign_order(db, order)
    return {"order": serialize_order(order), "assignment": serialize_assignment(assignment)}


@router.get("")
def list_orders(db: Session = Depends(get_db)):
    orders = db.query(Order).order_by(Order.id.desc()).all()
    return [serialize_order(order) for order in orders]


@router.get("/{order_id}")
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    assignment = (
        db.query(Assignment)
        .filter(Assignment.order_id == order_id)
        .order_by(Assignment.id.desc())
        .first()
    )
    updates = (
        db.query(StatusUpdate)
        .filter(StatusUpdate.order_id == order_id)
        .order_by(StatusUpdate.created_at)
        .all()
    )
    return {
        "order": serialize_order(order),
        "assignment": serialize_assignment(assignment),
        "updates": [serialize_status_update(update) for update in updates],
    }
