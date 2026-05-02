from pydantic import BaseModel, Field


class HeartbeatRequest(BaseModel):
    unit_id: int | None = None
    unit_code: str | None = None
    status: str = "online"


class UnitRegisterRequest(BaseModel):
    unit_code: str
    name: str
    city: str
    latitude: float
    longitude: float
    capabilities: str
    production_api_url: str
    production_public_url: str = ""
    max_daily_capacity: int = Field(default=20, ge=1)
