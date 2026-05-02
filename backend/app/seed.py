from datetime import datetime

from sqlalchemy.orm import Session

from app.modules.manufacturing_units.models import ManufacturingUnit
from app.modules.products.models import Product


def seed_data(db: Session):
    if db.query(Product).count() == 0:
        db.add_all(
            [
                Product(name="Classic Cotton Shirt", product_type="shirt", fabric="cotton", price=1499),
                Product(name="Premium Linen Shirt", product_type="shirt", fabric="linen", price=2499),
                Product(name="Formal Trouser", product_type="trouser", fabric="poly-viscose", price=1999),
                Product(name="Bulk Uniform Set", product_type="uniform", fabric="cotton blend", price=999),
            ]
        )

    if db.query(ManufacturingUnit).count() == 0:
        now = datetime.utcnow()
        db.add_all(
            [
                ManufacturingUnit(
                    unit_code="MUM-UNIT-001",
                    name="Mumbai Cotton Unit",
                    city="Mumbai",
                    latitude=19.0760,
                    longitude=72.8777,
                    status="online",
                    capabilities="shirt,trouser,uniform",
                    max_daily_capacity=30,
                    last_seen_at=now,
                ),
                ManufacturingUnit(
                    unit_code="BLR-UNIT-001",
                    name="Bangalore Premium Unit",
                    city="Bangalore",
                    latitude=12.9716,
                    longitude=77.5946,
                    status="offline",
                    capabilities="shirt,trouser",
                    max_daily_capacity=20,
                ),
                ManufacturingUnit(
                    unit_code="DEL-UNIT-001",
                    name="Delhi Bulk Unit",
                    city="Delhi",
                    latitude=28.6139,
                    longitude=77.2090,
                    status="offline",
                    capabilities="uniform,shirt",
                    max_daily_capacity=50,
                ),
            ]
        )

    db.commit()
