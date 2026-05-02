from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.config import settings
from app.modules.manufacturing_units.models import ManufacturingUnit
from app.modules.orders.models import Order
from app.shared.geo import distance_km


def get_ranked_units(
    db: Session,
    order: Order,
    excluded_unit_ids: list[int] | None = None,
) -> list[tuple[ManufacturingUnit, float]]:
    excluded = set(excluded_unit_ids or [])
    product_type = order.product.product_type
    cutoff = datetime.utcnow() - timedelta(seconds=settings.heartbeat_timeout_seconds)

    candidates = []
    units = db.query(ManufacturingUnit).filter(ManufacturingUnit.status == "online").all()
    for unit in units:
        if unit.id in excluded:
            continue
        if unit.last_seen_at is None or unit.last_seen_at < cutoff:
            continue
        if unit.current_load >= unit.max_daily_capacity:
            continue
        capabilities = [item.strip().lower() for item in unit.capabilities.split(",")]
        if product_type.lower() not in capabilities:
            continue

        distance = distance_km(
            order.delivery_latitude,
            order.delivery_longitude,
            unit.latitude,
            unit.longitude,
        )
        candidates.append((unit, distance))

    return sorted(candidates, key=lambda item: item[1])
