from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.modules.orders.models import Order
from app.modules.production.models import StatusUpdate
from app.modules.production.schemas import StatusUpdateCreate
from app.shared.constants import PRODUCTION_STATUSES
from app.shared.serializers import serialize_status_update

router = APIRouter(prefix="/orders/{order_id}/status-updates", tags=["production"])


@router.post("")
def create_status_update(
    order_id: int,
    payload: StatusUpdateCreate,
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if payload.status not in PRODUCTION_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid production status")

    update = StatusUpdate(order_id=order_id, **payload.model_dump())
    order.status = payload.status
    db.add(update)
    db.commit()
    db.refresh(update)
    return serialize_status_update(update)
