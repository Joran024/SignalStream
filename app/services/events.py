from app.db.tables import EventRecord
from app.realtime.pubsub import publish_event
from app.repositories.events import EventRepository
from app.schemas.events import EventCreate, EventPage, EventRead


class EventService:
    def __init__(self, repository: EventRepository):
        self.repository = repository

    async def ingest(self, command: EventCreate) -> EventRead:
        record = await self.repository.add(EventRecord(**command.model_dump()))
        response = EventRead.model_validate(record, from_attributes=True)
        await publish_event(record.event_type, response.model_dump(mode="json"))
        return response

    async def list(self, event_type: str | None, source: str | None, page: int, page_size: int) -> EventPage:
        records, total = await self.repository.list(event_type, source, page, page_size)
        return EventPage(
            items=[EventRead.model_validate(item, from_attributes=True) for item in records],
            page=page,
            page_size=page_size,
            total=total,
        )
