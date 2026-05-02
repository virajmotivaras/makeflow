from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.modules.manufacturing_units.models import ManufacturingUnit
from app.modules.manufacturing_units.schemas import HeartbeatRequest
from app.shared.serializers import serialize_unit

router = APIRouter(prefix="/units", tags=["manufacturing units"])


@router.get("")
def list_units(db: Session = Depends(get_db)):
    units = db.query(ManufacturingUnit).order_by(ManufacturingUnit.id).all()
    return [serialize_unit(unit) for unit in units]


@router.post("/heartbeat")
def heartbeat(payload: HeartbeatRequest, db: Session = Depends(get_db)):
    unit = db.get(ManufacturingUnit, payload.unit_id)
    if not unit:
        raise HTTPException(status_code=404, detail="Unit not found")

    unit.status = payload.status
    unit.last_seen_at = datetime.utcnow()
    db.commit()
    db.refresh(unit)
    return serialize_unit(unit)
