"""Persistence helpers for refresh token lifecycle management.

Functions in this module create, fetch, and revoke token records used by
refresh rotation.
"""

from datetime import UTC, datetime

from app.db.schemas.refresh_token import RefreshToken
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def create_refresh_token_record(
    db: AsyncSession,
    *,
    user_id,
    token_id: str,
    token_fingerprint: str,
    expires_at: datetime,
) -> RefreshToken:
    """Persist a newly issued refresh token record.

    Stores token metadata and fingerprint for later validation and revocation.
    """
    token = RefreshToken(
        user_id=user_id,
        token_id=token_id,
        token_fingerprint=token_fingerprint,
        expires_at=expires_at,
    )
    db.add(token)
    await db.flush()
    await db.refresh(token)
    return token


async def get_active_refresh_token_by_fingerprint(
    db: AsyncSession,
    token_fingerprint: str,
) -> RefreshToken | None:
    """Return an unrevoked and unexpired refresh token by fingerprint.

    Expired records are treated as inactive even if not explicitly revoked.
    """
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.token_fingerprint == token_fingerprint,
            RefreshToken.revoked_at.is_(None),
        )
    )
    token = result.scalar_one_or_none()

    if token and token.expires_at <= datetime.now(UTC):
        return None

    return token


async def revoke_refresh_token(db: AsyncSession, token: RefreshToken) -> None:
    """Mark a refresh token record as revoked.

    Revocation time is persisted so rotated or logged-out tokens cannot be
    reused.
    """
    token.revoked_at = datetime.now(UTC)
    await db.flush()
