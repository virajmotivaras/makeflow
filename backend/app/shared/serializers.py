def serialize_product(product):
    return {
        "id": product.id,
        "name": product.name,
        "product_type": product.product_type,
        "fabric": product.fabric,
        "price": product.price,
    }


def serialize_unit(unit):
    return {
        "id": unit.id,
        "unit_code": unit.unit_code,
        "name": unit.name,
        "city": unit.city,
        "latitude": unit.latitude,
        "longitude": unit.longitude,
        "status": unit.status,
        "capabilities": unit.capabilities,
        "production_api_url": unit.production_api_url,
        "production_public_url": unit.production_public_url,
        "max_daily_capacity": unit.max_daily_capacity,
        "current_load": unit.current_load,
        "last_seen_at": unit.last_seen_at.isoformat() if unit.last_seen_at else None,
    }


def serialize_order(order):
    return {
        "id": order.id,
        "customer_name": order.customer_name,
        "customer_phone": order.customer_phone,
        "delivery_address": order.delivery_address,
        "delivery_city": order.delivery_city,
        "delivery_latitude": order.delivery_latitude,
        "delivery_longitude": order.delivery_longitude,
        "product_id": order.product_id,
        "size": order.size,
        "quantity": order.quantity,
        "status": order.status,
        "created_at": order.created_at.isoformat() if order.created_at else None,
    }


def serialize_assignment(assignment):
    if assignment is None:
        return None
    return {
        "id": assignment.id,
        "order_id": assignment.order_id,
        "unit_id": assignment.unit_id,
        "status": assignment.status,
        "assigned_at": assignment.assigned_at.isoformat() if assignment.assigned_at else None,
        "accepted_at": assignment.accepted_at.isoformat() if assignment.accepted_at else None,
        "rejected_at": assignment.rejected_at.isoformat() if assignment.rejected_at else None,
    }


def serialize_status_update(update):
    return {
        "id": update.id,
        "order_id": update.order_id,
        "unit_id": update.unit_id,
        "status": update.status,
        "note": update.note,
        "created_at": update.created_at.isoformat() if update.created_at else None,
    }
