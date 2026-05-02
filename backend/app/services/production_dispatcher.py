import httpx

from app.modules.assignments.models import Assignment
from app.modules.manufacturing_units.models import ManufacturingUnit
from app.modules.orders.models import Order


def dispatch_production_job(order: Order, assignment: Assignment, unit: ManufacturingUnit) -> bool:
    if not unit.production_api_url:
        return False

    payload = {
        "assignment_id": assignment.id,
        "order_id": order.id,
        "unit_id": unit.id,
        "customer_name": order.customer_name,
        "delivery_city": order.delivery_city,
        "product_name": order.product.name,
        "product_type": order.product.product_type,
        "size": order.size,
        "quantity": order.quantity,
    }

    try:
        response = httpx.post(f"{unit.production_api_url}/jobs", json=payload, timeout=5)
        response.raise_for_status()
        return True
    except httpx.HTTPError:
        return False
