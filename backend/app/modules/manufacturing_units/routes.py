from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.modules.manufacturing_units.models import ManufacturingUnit
from app.modules.manufacturing_units.schemas import HeartbeatRequest, UnitRegisterRequest
from app.shared.serializers import serialize_unit

router = APIRouter(prefix="/units", tags=["manufacturing units"])


@router.get("")
def list_units(db: Session = Depends(get_db)):
    units = db.query(ManufacturingUnit).order_by(ManufacturingUnit.id).all()
    return [serialize_unit(unit) for unit in units]


@router.post("/heartbeat")
def heartbeat(payload: HeartbeatRequest, db: Session = Depends(get_db)):
    unit = None
    if payload.unit_id:
        unit = db.get(ManufacturingUnit, payload.unit_id)
    elif payload.unit_code:
        unit = (
            db.query(ManufacturingUnit)
            .filter(ManufacturingUnit.unit_code == payload.unit_code)
            .first()
        )

    if not unit:
        raise HTTPException(status_code=404, detail="Unit not found")

    unit.status = payload.status
    unit.last_seen_at = datetime.utcnow()
    db.commit()
    db.refresh(unit)
    return serialize_unit(unit)


@router.post("/register")
def register_unit(payload: UnitRegisterRequest, db: Session = Depends(get_db)):
    unit = (
        db.query(ManufacturingUnit)
        .filter(ManufacturingUnit.unit_code == payload.unit_code)
        .first()
    )

    if unit is None:
        unit = ManufacturingUnit(
            unit_code=payload.unit_code,
            name=payload.name,
            city=payload.city,
            latitude=payload.latitude,
            longitude=payload.longitude,
            capabilities=payload.capabilities,
            production_api_url=payload.production_api_url,
            production_public_url=payload.production_public_url,
            max_daily_capacity=payload.max_daily_capacity,
            status="online",
            last_seen_at=datetime.utcnow(),
        )
        db.add(unit)
    else:
        unit.name = payload.name
        unit.city = payload.city
        unit.latitude = payload.latitude
        unit.longitude = payload.longitude
        unit.capabilities = payload.capabilities
        unit.production_api_url = payload.production_api_url
        unit.production_public_url = payload.production_public_url
        unit.max_daily_capacity = payload.max_daily_capacity
        unit.status = "online"
        unit.last_seen_at = datetime.utcnow()

    db.commit()
    db.refresh(unit)
    return serialize_unit(unit)
