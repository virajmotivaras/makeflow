from uuid import uuid4
import asyncio
import httpx

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app import central_client
from app.config import settings
from app.database import connect, get_setting, init_db, set_setting
from app.schemas import ProductionJobCreate, StatusUpdateCreate

app = FastAPI(title="Makeflow Production Service")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def row_to_dict(row):
    return dict(row) if row else None


def ensure_unit_code() -> str:
    configured = settings.unit_code.strip()
    stored = get_setting("unit_code")
    if configured:
        if stored != configured:
            set_setting("unit_code", configured)
        return configured
    if stored:
        return stored

    generated = f"UNIT-{uuid4().hex[:8].upper()}"
    set_setting("unit_code", generated)
    return generated


@app.on_event("startup")
async def startup():
    init_db()
    unit_code = ensure_unit_code()
    for _attempt in range(20):
        try:
            registered = await central_client.register_unit(unit_code)
            set_setting("unit_id", str(registered["id"]))
            return
        except httpx.HTTPError:
            await asyncio.sleep(2)
    raise RuntimeError("Could not register production unit with central backend")


@app.get("/health")
def health():
    unit_code = ensure_unit_code()
    return {
        "status": "ok",
        "unit_id": get_setting("unit_id"),
        "unit_code": unit_code,
        "unit_name": settings.unit_name,
    }


@app.post("/heartbeat")
async def heartbeat():
    return await central_client.send_heartbeat(ensure_unit_code())


@app.post("/jobs")
def create_job(payload: ProductionJobCreate):
    local_unit_id = get_setting("unit_id")
    if local_unit_id and payload.unit_id != int(local_unit_id):
        raise HTTPException(status_code=409, detail="Job was sent to the wrong production unit")

    with connect() as db:
        db.execute(
            """
            INSERT INTO production_jobs (
                assignment_id, order_id, unit_id, customer_name, delivery_city,
                product_name, product_type, size, quantity, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending')
            ON CONFLICT(order_id) DO UPDATE SET
                assignment_id = excluded.assignment_id,
                status = production_jobs.status,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                payload.assignment_id,
                payload.order_id,
                payload.unit_id,
                payload.customer_name,
                payload.delivery_city,
                payload.product_name,
                payload.product_type,
                payload.size,
                payload.quantity,
            ),
        )
        job = db.execute(
            "SELECT * FROM production_jobs WHERE order_id = ?",
            (payload.order_id,),
        ).fetchone()
        return row_to_dict(job)


@app.get("/jobs")
def list_jobs():
    with connect() as db:
        jobs = db.execute("SELECT * FROM production_jobs ORDER BY id DESC").fetchall()
        return [row_to_dict(job) for job in jobs]


@app.post("/jobs/{order_id}/accept")
async def accept_job(order_id: int):
    with connect() as db:
        job = db.execute("SELECT * FROM production_jobs WHERE order_id = ?", (order_id,)).fetchone()
        if not job:
            raise HTTPException(status_code=404, detail="Production job not found")
        db.execute(
            "UPDATE production_jobs SET status = 'accepted', updated_at = CURRENT_TIMESTAMP WHERE order_id = ?",
            (order_id,),
        )

    return await central_client.accept_assignment(job["assignment_id"])


@app.post("/jobs/{order_id}/reject")
async def reject_job(order_id: int):
    with connect() as db:
        job = db.execute("SELECT * FROM production_jobs WHERE order_id = ?", (order_id,)).fetchone()
        if not job:
            raise HTTPException(status_code=404, detail="Production job not found")
        db.execute(
            "UPDATE production_jobs SET status = 'rejected', updated_at = CURRENT_TIMESTAMP WHERE order_id = ?",
            (order_id,),
        )

    return await central_client.reject_assignment(job["assignment_id"])


@app.post("/jobs/{order_id}/status-updates")
async def create_status_update(order_id: int, payload: StatusUpdateCreate):
    with connect() as db:
        job = db.execute("SELECT * FROM production_jobs WHERE order_id = ?", (order_id,)).fetchone()
        if not job:
            raise HTTPException(status_code=404, detail="Production job not found")
        db.execute(
            """
            INSERT INTO production_updates (order_id, status, note, synced)
            VALUES (?, ?, ?, 0)
            """,
            (order_id, payload.status, payload.note),
        )
        db.execute(
            "UPDATE production_jobs SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE order_id = ?",
            (payload.status, order_id),
        )

    local_unit_id = get_setting("unit_id")
    if not local_unit_id:
        raise HTTPException(status_code=409, detail="Production unit is not registered")

    synced = await central_client.sync_status_update(
        int(local_unit_id),
        order_id,
        payload.status,
        payload.note,
    )
    with connect() as db:
        db.execute(
            "UPDATE production_updates SET synced = 1 WHERE order_id = ? AND status = ? AND note = ?",
            (order_id, payload.status, payload.note),
        )
    return synced
