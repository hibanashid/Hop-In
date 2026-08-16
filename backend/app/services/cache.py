"""
Thin cache wrapper. Uses Redis when REDIS_URL is set, otherwise falls back
to an in-process dict (fine for local dev / a single container).

Google Places and OpenRouteService calls are the most expensive and
slowest part of generating an itinerary, so caching them by request
signature is one of the highest-leverage performance wins available.
"""
import json
import time
from typing import Any

from app.config import get_settings

settings = get_settings()

_memory_store: dict[str, tuple[float, str]] = {}
_redis_client = None


def _get_redis():
    global _redis_client
    if _redis_client is None and settings.redis_url:
        import redis.asyncio as redis
        _redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


async def cache_get(key: str) -> Any | None:
    r = _get_redis()
    if r is not None:
        raw = await r.get(key)
        return json.loads(raw) if raw else None

    entry = _memory_store.get(key)
    if not entry:
        return None
    expires_at, raw = entry
    if time.time() > expires_at:
        _memory_store.pop(key, None)
        return None
    return json.loads(raw)


async def cache_set(key: str, value: Any, ttl: int | None = None) -> None:
    ttl = ttl or settings.cache_ttl_seconds
    raw = json.dumps(value)
    r = _get_redis()
    if r is not None:
        await r.set(key, raw, ex=ttl)
        return
    _memory_store[key] = (time.time() + ttl, raw)
