import pytest
from pydantic import ValidationError

from app.schemas.events import EventCreate


def test_event_requires_meaningful_type():
    with pytest.raises(ValidationError):
        EventCreate(event_type="x", source="api", payload={})


def test_event_accepts_json_payload():
    event = EventCreate(event_type="order.created", source="checkout", payload={"order_id": 42})
    assert event.payload["order_id"] == 42
