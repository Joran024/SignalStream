import asyncio

from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.rate_limit import enforce_rate_limit
from app.core.security import require_api_key
from app.db.session import get_session
from app.realtime.channels import channel_for
from app.realtime.pubsub import redis_client
from app.repositories.events import EventRepository
from app.schemas.events import EventCreate, EventPage, EventRead
from app.services.events import EventService

router = APIRouter()


def service(session: AsyncSession = Depends(get_session)) -> EventService:
    return EventService(EventRepository(session))


@router.post("/events", response_model=EventRead, status_code=201)
async def ingest_event(
    body: EventCreate,
    api_key: str = Depends(require_api_key),
    svc: EventService = Depends(service),
):
    await enforce_rate_limit(api_key)
    return await svc.ingest(body)


@router.get("/events", response_model=EventPage, dependencies=[Depends(require_api_key)])
async def list_events(
    event_type: str | None = None,
    source: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    svc: EventService = Depends(service),
):
    return await svc.list(event_type, source, page, page_size)


@router.websocket("/stream/{event_type}")
async def event_stream(websocket: WebSocket, event_type: str, api_key: str = Query(...)):
    if api_key != settings.api_key:
        await websocket.close(code=4401)
        return
    await websocket.accept()
    pubsub = redis_client.pubsub()
    await pubsub.subscribe(channel_for(event_type))
    try:
        while True:
            message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if message:
                await websocket.send_text(message["data"])
            else:
                await asyncio.sleep(0.05)
    except WebSocketDisconnect:
        pass
    finally:
        await pubsub.unsubscribe(channel_for(event_type))
        await pubsub.aclose()
