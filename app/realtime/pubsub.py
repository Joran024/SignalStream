import json

from redis.asyncio import Redis

from app.core.config import settings
from app.realtime.channels import channel_for

redis_client = Redis.from_url(settings.redis_url, decode_responses=True)


async def publish_event(event_type: str, message: dict) -> None:
    await redis_client.publish(channel_for(event_type), json.dumps(message, default=str))
