from pydantic import BaseModel


class HeartbeatRequest(BaseModel):
    unit_id: int
    status: str = "online"
