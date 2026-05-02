from sqlalchemy.orm import Session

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

    db.commit()
