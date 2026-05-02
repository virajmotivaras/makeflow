from pydantic import BaseModel


class StatusUpdateCreate(BaseModel):
    unit_id: int
    status: str
    note: str = ""
