"""Async Redis client singleton for the user service.

Provides a shared connection pool and a dependency-free accessor used by
repository functions. Lifecycle (connect / disconnect) is managed by the
FastAPI lifespan handler in main.py.
"""

import redis.asyncio as aioredis
from app.core.config import settings

_redis_client: aioredis.Redis | None = None


async def init_redis() -> None:
    """Create the global Redis connection pool and verify connectivity.

    Must be called once during application startup before any repository
    function attempts to use the Redis client.
    """
    global _redis_client
    _redis_client = aioredis.Redis(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        db=settings.REDIS_DB,
        password=settings.REDIS_PASSWORD or None,
        decode_responses=True,
        socket_connect_timeout=5,
    )
    await _redis_client.ping()


async def close_redis() -> None:
    """Close the Redis connection pool on application shutdown.

    Releases all pooled connections so the process exits cleanly.
    """
    global _redis_client
    if _redis_client is not None:
        await _redis_client.aclose()
        _redis_client = None


def get_redis() -> aioredis.Redis:
    """Return the active Redis client.

    Raises RuntimeError if init_redis() has not been called yet.
    """
    if _redis_client is None:
        raise RuntimeError("Redis client is not initialised. Call init_redis() first.")
    return _redis_client
