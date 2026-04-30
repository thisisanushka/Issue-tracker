"""Redis-backed persistence for refresh token lifecycle management.

Each refresh token is stored under a key derived from its SHA-256 fingerprint
so the lookup strategy stays consistent with the rest of the auth flow.
The Redis TTL acts as the authoritative expiry — no manual expiry checks are
needed at query time.
"""

import json
from datetime import timedelta

from app.core.redis_client import get_redis

_KEY_PREFIX = "rt:"


def _key(fingerprint: str) -> str:
    """Build the namespaced Redis key for a given token fingerprint.

    Namespacing prevents accidental collisions with other key categories stored
    in the same Redis database.
    """
    return f"{_KEY_PREFIX}{fingerprint}"


async def save_refresh_token(
    *,
    fingerprint: str,
    jti: str,
    user_id: str,
    email: str,
    username: str | None,
    ttl: timedelta,
) -> None:
    """Persist refresh token metadata in Redis with an automatic expiry.

    The raw token string is never stored — only the SHA-256 fingerprint is
    used as the key, keeping the same security model as the SQL implementation.
    Redis TTL is set to the full refresh token lifetime so keys self-expire
    without any background cleanup.
    """
    client = get_redis()
    payload = json.dumps(
        {
            "jti": jti,
            "user_id": user_id,
            "email": email,
            "username": username,
        }
    )
    await client.setex(_key(fingerprint), int(ttl.total_seconds()), payload)


async def get_refresh_token(fingerprint: str) -> dict | None:
    """Return the token metadata stored under a fingerprint, or None.

    Returns None if the key is absent — either it has expired naturally via
    the Redis TTL or it was explicitly deleted on logout or rotation.
    """
    client = get_redis()
    raw = await client.get(_key(fingerprint))
    if raw is None:
        return None
    return json.loads(raw)


async def delete_refresh_token(fingerprint: str) -> None:
    """Remove a refresh token entry for the given fingerprint.

    Idempotent — deleting an already-absent key is a no-op. Used both on
    logout (immediate revocation) and on rotation (single-use enforcement).
    """
    client = get_redis()
    await client.delete(_key(fingerprint))
