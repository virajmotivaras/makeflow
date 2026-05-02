from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ManufacturingUnit(Base):
    __tablename__ = "manufacturing_units"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    unit_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    city: Mapped[str] = mapped_column(String(80), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="offline")
    capabilities: Mapped[str] = mapped_column(String(300), nullable=False)
    production_api_url: Mapped[str] = mapped_column(String(200), default="")
    production_public_url: Mapped[str] = mapped_column(String(200), default="")
    max_daily_capacity: Mapped[int] = mapped_column(Integer, default=20)
    current_load: Mapped[int] = mapped_column(Integer, default=0)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
