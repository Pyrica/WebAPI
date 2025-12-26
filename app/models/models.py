from __future__ import annotations
from datetime import datetime
from sqlmodel import SQLModel, Field


class ItemModel(SQLModel, table=True):
    __tablename__ = "items"

    id: int | None = Field(default=None, primary_key=True)

    city: str
    latitude: float
    longitude: float

    temperature: float | None = None
    windspeed: float | None = None
    winddirection: float | None = None
    weathercode: int | None = None

    observed_at: datetime | None = None
    origin: str = "auto"

    created_at: datetime = Field(default_factory=datetime.utcnow)
