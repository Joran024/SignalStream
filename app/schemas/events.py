from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class EventCreate(BaseModel):
    event_type: str = Field(min_length=3, max_length=120, examples=["order.created"])
    source: str = Field(min_length=2, max_length=120, examples=["checkout-api"])
    payload: dict = Field(default_factory=dict)


class EventRead(BaseModel):
    id: UUID
    event_type: str
    source: str
    payload: dict
    created_at: datetime


class EventPage(BaseModel):
    items: list[EventRead]
    page: int
    page_size: int
    total: int
