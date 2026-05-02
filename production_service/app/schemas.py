from pydantic import BaseModel


class ProductionJobCreate(BaseModel):
    assignment_id: int
    order_id: int
    unit_id: int
    customer_name: str
    delivery_city: str
    product_name: str
    product_type: str
    size: str
    quantity: int


class StatusUpdateCreate(BaseModel):
    status: str
    note: str = ""
