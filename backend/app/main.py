from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.migrations import run_startup_migrations
from app.modules.assignments import models as assignment_models
from app.modules.assignments.routes import router as assignments_router
from app.modules.manufacturing_units import models as unit_models
from app.modules.manufacturing_units.routes import router as units_router
from app.modules.orders import models as order_models
from app.modules.orders.routes import router as orders_router
from app.modules.products import models as product_models
from app.modules.products.routes import router as products_router
from app.modules.production import models as production_models
from app.modules.production.routes import router as production_router
from app.seed import seed_data

app = FastAPI(title="Makeflow API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products_router)
app.include_router(units_router)
app.include_router(orders_router)
app.include_router(assignments_router)
app.include_router(production_router)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    run_startup_migrations()
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok"}
