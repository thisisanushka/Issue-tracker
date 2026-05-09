"""Redis-backed persistence for password reset token lifecycle management."""

import json
import secrets
from datetime import timedelta

from app.core.redis_client import get_redis

_KEY_PREFIX = "prt:"


def _key(token: str) -> str:
    """Build the namespaced Redis key for a given reset token."""
    return f"{_KEY_PREFIX}{token}"


def generate_reset_token() -> str:
    """Generate a cryptographically secure URL-safe reset token."""
    return secrets.token_urlsafe(32)


async def save_reset_token(
    *,
    token: str,
    user_id: str,
    email: str,
    ttl: timedelta,
) -> None:
    """Persist reset token metadata in Redis with automatic expiry."""
    client = get_redis()

    payload = json.dumps(
        {
            "user_id": user_id,
            "email": email,
        }
    )

    await client.setex(
        _key(token),
        int(ttl.total_seconds()),
        payload,
    )


async def get_reset_token(token: str) -> dict | None:
    """Return the reset token metadata or None if absent."""
    client = get_redis()

    raw = await client.get(_key(token))

    if raw is None:
        return None

    return json.loads(raw)


async def delete_reset_token(token: str) -> None:
    """Delete a reset token entry."""
    client = get_redis()

    await client.delete(_key(token))
