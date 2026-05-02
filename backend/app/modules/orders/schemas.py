from pydantic import BaseModel, Field


class OrderCreate(BaseModel):
    customer_name: str
    customer_phone: str
    delivery_address: str
    delivery_city: str
    delivery_latitude: float
    delivery_longitude: float
    product_id: int
    size: str
    quantity: int = Field(default=1, ge=1)
