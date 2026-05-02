import httpx

from app.config import settings


async def register_unit(unit_code: str):
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(
            f"{settings.central_api_url}/units/register",
            json={
                "unit_code": unit_code,
                "name": settings.unit_name,
                "city": settings.unit_city,
                "latitude": settings.unit_latitude,
                "longitude": settings.unit_longitude,
                "capabilities": settings.unit_capabilities,
                "production_api_url": settings.production_api_url,
                "production_public_url": settings.production_public_url,
                "max_daily_capacity": settings.unit_max_daily_capacity,
            },
        )
        response.raise_for_status()
        return response.json()


async def send_heartbeat(unit_code: str):
    async with httpx.AsyncClient(timeout=5) as client:
        response = await client.post(
            f"{settings.central_api_url}/units/heartbeat",
            json={"unit_code": unit_code, "status": "online"},
        )
        response.raise_for_status()
        return response.json()


async def accept_assignment(assignment_id: int):
    async with httpx.AsyncClient(timeout=8) as client:
        response = await client.post(
            f"{settings.central_api_url}/assignments/{assignment_id}/accept"
        )
        response.raise_for_status()
        return response.json()


async def reject_assignment(assignment_id: int):
    async with httpx.AsyncClient(timeout=8) as client:
        response = await client.post(
            f"{settings.central_api_url}/assignments/{assignment_id}/reject"
        )
        response.raise_for_status()
        return response.json()


async def sync_status_update(unit_id: int, order_id: int, status: str, note: str):
    async with httpx.AsyncClient(timeout=8) as client:
        response = await client.post(
            f"{settings.central_api_url}/orders/{order_id}/status-updates",
            json={"unit_id": unit_id, "status": status, "note": note},
        )
        response.raise_for_status()
        return response.json()
