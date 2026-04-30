"""Auth application services for OAuth, JWT sessions, and credentials flows."""

import re
from datetime import timedelta
from typing import Any
from urllib.parse import urlencode
from uuid import UUID

from app.core.config import settings
from app.core.security import (
    cookie_max_age_seconds,
    create_token,
    hash_password,
    parse_token_cookie,
    refresh_token_fingerprint,
    verify_password,
)
from app.db.schemas.user import User
from app.models.auth import AuthResult, SessionTokens, UserResponse
from app.repo.redis_token_repo import (
    delete_refresh_token,
    get_refresh_token,
    save_refresh_token,
)
from app.repo.user_repo import (
    create_email_user,
    get_user_by_email,
    get_user_by_username,
)
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession


async def issue_session_tokens_from_claims(
    *,
    user_id: UUID,
    email: str,
    username: str | None = None,
) -> SessionTokens:
    """Issue access and refresh tokens from identity claims."""
    access_token, _, _ = create_token(
        subject=str(user_id),
        email=email,
        token_type="access",
        username=username,
    )
    refresh_token, refresh_jti, refresh_expires_at = create_token(
        subject=str(user_id),
        email=email,
        token_type="refresh",
        username=username,
    )

    fingerprint = refresh_token_fingerprint(refresh_token)
    ttl = timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)

    await save_refresh_token(
        fingerprint=fingerprint,
        jti=refresh_jti,
        user_id=str(user_id),
        email=email,
        username=username,
        ttl=ttl,
    )

    return SessionTokens(
        access_token=access_token,
        refresh_token=refresh_token,
        refresh_expires_at=refresh_expires_at,
    )


async def issue_session_tokens(user: User) -> SessionTokens:
    """Issue tokens from User model."""
    return await issue_session_tokens_from_claims(
        user_id=user.id,
        email=user.email,
        username=user.username,
    )


async def rotate_refresh_token(refresh_token: str) -> tuple[UUID, SessionTokens]:
    """Rotate refresh token and enforce single use."""
    payload = parse_token_cookie(refresh_token, expected_type="refresh")
    fingerprint = refresh_token_fingerprint(refresh_token)

    stored = await get_refresh_token(fingerprint)
    if stored is None:
        raise ValueError("Refresh token is revoked or expired")

    await delete_refresh_token(fingerprint)

    tokens = await issue_session_tokens_from_claims(
        user_id=UUID(payload["sub"]),
        email=payload["email"],
        username=payload.get("username"),
    )

    return UUID(payload["sub"]), tokens


async def revoke_refresh_token_from_cookie(refresh_token: str | None) -> None:
    """Revoke refresh token safely."""
    if not refresh_token:
        return

    try:
        parse_token_cookie(refresh_token, expected_type="refresh")
    except Exception:  # noqa: BLE001
        return

    fingerprint = refresh_token_fingerprint(refresh_token)
    await delete_refresh_token(fingerprint)


def _normalize_username_seed(seed: str) -> str:
    """Normalize username."""
    normalized = re.sub(r"[^a-z0-9]+", "", seed.lower())
    return normalized[:24] if normalized else "user"


async def signup_user(
    db: AsyncSession,
    *,
    email: str,
    password: str,
    username: str,
) -> AuthResult:
    """Signup user."""
    email = email.lower()
    if await get_user_by_email(db, email):
        raise HTTPException(status_code=400, detail="Email already registered")

    username = _normalize_username_seed(username)
    if await get_user_by_username(db, username):
        raise HTTPException(status_code=400, detail="Username already taken")

    user = await create_email_user(
        db,
        email=email,
        password_hash=hash_password(password),
        username=username,
    )
    tokens = await issue_session_tokens(user)
    await db.commit()
    return AuthResult(user=user, tokens=tokens)


async def signin_user(
    db: AsyncSession,
    *,
    email: str,
    password: str,
) -> AuthResult:
    """Signin user."""
    user = await get_user_by_email(db, email.lower())

    if not user or not user.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    tokens = await issue_session_tokens(user)
    await db.commit()
    return AuthResult(user=user, tokens=tokens)


async def refresh_user_session(refresh_token: str | None) -> SessionTokens:
    """Refresh session using redis-based token rotation."""
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token",
        )

    try:
        _, tokens = await rotate_refresh_token(refresh_token)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    return tokens


def set_auth_cookies(response: Any, *, access_token: str, refresh_token: str) -> None:
    """Set auth cookies."""
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        domain=settings.COOKIE_DOMAIN,
        max_age=cookie_max_age_seconds("access"),
        path="/",
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        domain=settings.COOKIE_DOMAIN,
        max_age=cookie_max_age_seconds("refresh"),
        path="/api/v1/auth",
    )


def clear_auth_cookies(response: Any) -> None:
    """Clear auth cookies."""
    response.delete_cookie("access_token", path="/", domain=settings.COOKIE_DOMAIN)
    response.delete_cookie(
        "refresh_token", path="/api/v1/auth", domain=settings.COOKIE_DOMAIN
    )


def build_user_response(user: User) -> UserResponse:
    """Build response."""
    return UserResponse(
        id=str(user.id),
        email=user.email,
        username=user.username,
        role=None,
    )


def error_redirect_url(message: str) -> str:
    """Build error redirect."""
    query = urlencode({"error": message})
    return f"{settings.FRONTEND_ERROR_REDIRECT_URL}?{query}"
