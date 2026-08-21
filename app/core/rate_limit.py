import time

from fastapi import HTTPException, status

from app.core.config import settings
from app.realtime.pubsub import redis_client


async def enforce_rate_limit(identity: str) -> None:
    window = int(time.time() // 60)
    key = f"rate:{identity}:{window}"
    count = await redis_client.incr(key)
    if count == 1:
        await redis_client.expire(key, 70)
    if count > settings.rate_limit_per_minute:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Rate limit exceeded")
