from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.tables import EventRecord


class EventRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, record: EventRecord) -> EventRecord:
        self.session.add(record)
        await self.session.commit()
        await self.session.refresh(record)
        return record

    async def list(self, event_type: str | None, source: str | None, page: int, page_size: int):
        filters = []
        if event_type:
            filters.append(EventRecord.event_type == event_type)
        if source:
            filters.append(EventRecord.source == source)

        total = await self.session.scalar(select(func.count()).select_from(EventRecord).where(*filters))
        stmt = (
            select(EventRecord)
            .where(*filters)
            .order_by(EventRecord.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        rows = (await self.session.scalars(stmt)).all()
        return list(rows), int(total or 0)
