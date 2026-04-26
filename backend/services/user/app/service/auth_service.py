"""Session token orchestration for OAuth-authenticated users.

This module issues JWT pairs, performs refresh token rotation, and revokes
refresh sessions based on cookie input.
"""

from datetime import datetime
from uuid import UUID

from app.core.security import (
    create_token,
    parse_token_cookie,
    refresh_token_fingerprint,
)
from app.db.schemas.user import User
from app.repo.refresh_token_repo import (
    create_refresh_token_record,
    get_active_refresh_token_by_fingerprint,
    revoke_refresh_token,
)
from sqlalchemy.ext.asyncio import AsyncSession


class SessionTokens(dict):
    """Lightweight typed container for issued session tokens.

    Includes both JWT values and refresh token expiration metadata.
    """

    access_token: str
    refresh_token: str
    refresh_expires_at: datetime


async def issue_session_tokens_from_claims(
    db: AsyncSession,
    *,
    user_id: UUID,
    email: str,
    role: str,
) -> SessionTokens:
    """Issue access and refresh tokens from identity claims.

    The refresh token fingerprint is persisted so future refresh requests can
    be validated and revoked.
    """
    access_token, _, _ = create_token(
        subject=str(user_id),
        email=email,
        role=role,
        token_type="access",
    )
    refresh_token, refresh_jti, refresh_expires_at = create_token(
        subject=str(user_id),
        email=email,
        role=role,
        token_type="refresh",
    )

    await create_refresh_token_record(
        db,
        user_id=user_id,
        token_id=refresh_jti,
        token_fingerprint=refresh_token_fingerprint(refresh_token),
        expires_at=refresh_expires_at,
    )

    return SessionTokens(
        access_token=access_token,
        refresh_token=refresh_token,
        refresh_expires_at=refresh_expires_at,
    )


async def issue_session_tokens(db: AsyncSession, user: User) -> SessionTokens:
    """Issue a session token pair from a User model instance.

    This is a convenience wrapper that maps user fields to claim values.
    """
    return await issue_session_tokens_from_claims(
        db,
        user_id=user.id,
        email=user.email,
        role=user.role.value,
    )


async def rotate_refresh_token(
    db: AsyncSession, refresh_token: str
) -> tuple[UUID, SessionTokens]:
    """Rotate a valid refresh token and return a new token pair.

    The existing refresh record is revoked before issuing replacement tokens
    to enforce one-time token use.
    """
    payload = parse_token_cookie(refresh_token, expected_type="refresh")
    fingerprint = refresh_token_fingerprint(refresh_token)
    db_token = await get_active_refresh_token_by_fingerprint(db, fingerprint)

    if db_token is None:
        raise ValueError("Refresh token is revoked or expired")

    await revoke_refresh_token(db, db_token)

    tokens = await issue_session_tokens_from_claims(
        db,
        user_id=UUID(payload["sub"]),
        email=payload["email"],
        role=payload["role"],
    )
    return UUID(payload["sub"]), tokens


async def revoke_refresh_token_from_cookie(
    db: AsyncSession, refresh_token: str | None
) -> None:
    """Best-effort revocation of a refresh token provided via cookie.

    Missing or invalid tokens are ignored so logout flows remain idempotent.
    """
    if not refresh_token:
        return

    try:
        parse_token_cookie(refresh_token, expected_type="refresh")
    except Exception:  # noqa: BLE001
        return

    fingerprint = refresh_token_fingerprint(refresh_token)
    db_token = await get_active_refresh_token_by_fingerprint(db, fingerprint)
    if db_token is None:
        return

    await revoke_refresh_token(db, db_token)
