# SignalStream

Realtime event ingestion service built with **FastAPI, PostgreSQL, Redis Pub/Sub and WebSockets**.
It is intentionally compact enough to explain in an interview while still showing production-minded backend patterns.

## What the code actually implements

- Async FastAPI REST endpoints for ingesting and querying events.
- PostgreSQL persistence through SQLAlchemy async sessions.
- Filtering and pagination by event type and source.
- Redis Pub/Sub fan-out after an event is persisted.
- WebSocket subscriptions per event type.
- Redis-backed fixed-window rate limiting on ingestion.
- API-key protection for REST endpoints and WebSocket connections.
- Docker Compose for PostgreSQL, Redis and the API.
- Pytest tests and a GitHub Actions CI workflow.

## Run locally

```bash
cp .env.example .env
docker compose up --build
```

Swagger: `http://localhost:8010/docs`

Use header `X-Api-Key: signalstream-local-key`.

## Example

```json
POST /api/events
{
  "event_type": "order.created",
  "source": "checkout-api",
  "payload": {"order_id": 42, "total": 129.50}
}
```

Connect to `ws://localhost:8010/api/stream/order.created?api_key=signalstream-local-key` to receive matching events live.

## Architecture

`API -> Service -> Repository -> PostgreSQL`, followed by `Service -> Redis Pub/Sub -> WebSocket subscribers`.

This project does not claim durable message delivery. Redis Pub/Sub is used for low-latency realtime fan-out; PostgreSQL remains the durable event history.
