"""Auth application services for OAuth, JWT sessions, and credentials flows."""

import re
from typing import Any
from urllib.parse import urlencode
from uuid import UUID

from app.core.config import settings
from app.core.oauth import (
    OAuthError,
    build_google_authorization_url,
    exchange_code_for_tokens,
    verify_google_id_token,
)
from app.core.security import (
    cookie_max_age_seconds,
    create_token,
    generate_nonce,
    generate_state,
    hash_password,
    parse_token_cookie,
    refresh_token_fingerprint,
    verify_password,
)
from app.db.schemas.user import User
from app.models.auth import AuthResult, GoogleLoginContext, SessionTokens, UserResponse
from app.repo.refresh_token_repo import (
    create_refresh_token_record,
    get_active_refresh_token_by_fingerprint,
    revoke_refresh_token,
)
from app.repo.user_repo import (
    create_email_user,
    create_google_user,
    get_user_by_email,
    get_user_by_username,
    update_google_profile,
)
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession


async def issue_session_tokens_from_claims(
    db: AsyncSession,
    *,
    user_id: UUID,
    email: str,
    role: str,
    username: str | None = None,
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
        username=username,
    )
    refresh_token, refresh_jti, refresh_expires_at = create_token(
        subject=str(user_id),
        email=email,
        role=role,
        token_type="refresh",
        username=username,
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
        username=user.username,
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
        username=payload.get("username"),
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
    await db.commit()


def _normalize_username_seed(seed: str) -> str:
    """Normalize a username seed into a stable ASCII-safe base."""

    normalized = re.sub(r"[^a-z0-9]+", "", seed.lower())
    if not normalized:
        return "user"
    return normalized[:24]


async def _ensure_unique_username(db: AsyncSession, preferred: str) -> str:
    """Generate a collision-safe username by appending numeric suffixes."""

    base = _normalize_username_seed(preferred)
    existing = await get_user_by_username(db, base)
    if existing is None:
        return base

    suffix = 2
    while True:
        suffix_str = str(suffix)
        candidate = f"{base[: 24 - len(suffix_str)]}{suffix_str}"
        existing = await get_user_by_username(db, candidate)
        if existing is None:
            return candidate
        suffix += 1


def prepare_google_login() -> GoogleLoginContext:
    """Prepare the Google authorization redirect and cookie values."""

    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Google OAuth credentials are not configured",
        )

    state = generate_state()
    nonce = generate_nonce()
    return GoogleLoginContext(
        authorization_url=build_google_authorization_url(state=state, nonce=nonce),
        state=state,
        nonce=nonce,
    )


async def authenticate_google_callback(
    db: AsyncSession,
    *,
    code: str | None,
    state: str | None,
    expected_state: str | None,
    nonce: str | None,
) -> AuthResult:
    """Validate Google callback input, link the local user, and issue tokens."""

    try:
        google_claims = await resolve_google_claims(
            code=code,
            state=state,
            expected_state=expected_state,
            nonce=nonce,
        )
        email = google_claims["email"].lower()
        google_sub = google_claims["sub"]
        avatar = google_claims.get("picture")

        user = await get_user_by_email(db, email)
        if user is None:
            preferred_username = google_claims.get("name") or email.split("@")[0]
            username = await _ensure_unique_username(db, preferred_username)
            user = await create_google_user(
                db,
                email=email,
                google_sub=google_sub,
                username=username,
                avatar=avatar,
            )
        else:
            user = await update_google_profile(
                db,
                user=user,
                google_sub=google_sub,
                avatar=avatar,
            )

        tokens = await issue_session_tokens(db, user)
        await db.commit()
        return AuthResult(user=user, tokens=tokens)
    except Exception:
        await db.rollback()
        raise


async def signup_user(
    db: AsyncSession,
    *,
    email: str,
    password: str,
    username: str,
) -> AuthResult:
    """Register a new email/password user and issue session tokens."""

    normalized_email = email.lower()
    existing = await get_user_by_email(db, normalized_email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    normalized_username = _normalize_username_seed(username)
    existing_username = await get_user_by_username(db, normalized_username)
    if existing_username:
        raise HTTPException(status_code=400, detail="Username already taken")

    user = await create_email_user(
        db,
        email=normalized_email,
        password_hash=hash_password(password),
        username=normalized_username,
    )
    tokens = await issue_session_tokens(db, user)
    await db.commit()
    return AuthResult(user=user, tokens=tokens)


async def signin_user(
    db: AsyncSession,
    *,
    email: str,
    password: str,
) -> AuthResult:
    """Authenticate an email/password user and issue session tokens."""

    user = await get_user_by_email(db, email.lower())

    if not user or not user.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    tokens = await issue_session_tokens(db, user)
    await db.commit()
    return AuthResult(user=user, tokens=tokens)


async def refresh_user_session(
    db: AsyncSession,
    refresh_token: str | None,
) -> SessionTokens:
    """Rotate a refresh token cookie into a fresh token pair."""

    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token",
        )

    try:
        _, tokens = await rotate_refresh_token(db, refresh_token)
    except ValueError as exc:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    await db.commit()
    return tokens


def read_current_identity(access_token: str | None) -> dict[str, Any]:
    """Return selected identity claims from the current access token cookie."""

    payload = parse_token_cookie(access_token, expected_type="access")
    return {
        "id": payload.get("sub"),
        "email": payload.get("email"),
        "username": payload.get("username"),
        "role": payload.get("role"),
    }


async def resolve_google_claims(
    *,
    code: str | None,
    state: str | None,
    expected_state: str | None,
    nonce: str | None,
) -> dict[str, Any]:
    """Validate callback parameters and return verified Google claims."""

    if not code or not state or not expected_state or not nonce:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing OAuth callback parameters",
        )

    if state != expected_state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OAuth state validation failed",
        )

    try:
        token_data = await exchange_code_for_tokens(code)
        id_token = token_data.get("id_token")
        if not id_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Google token response missing id_token",
            )

        return verify_google_id_token(id_token, nonce=nonce)
    except OAuthError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


def set_auth_cookies(response: Any, *, access_token: str, refresh_token: str) -> None:
    """Attach access and refresh tokens as HTTP-only cookies."""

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
    """Remove authentication cookies from the response."""

    response.delete_cookie(
        key="access_token",
        domain=settings.COOKIE_DOMAIN,
        path="/",
    )
    response.delete_cookie(
        key="refresh_token",
        domain=settings.COOKIE_DOMAIN,
        path="/api/v1/auth",
    )


def build_user_response(user: User) -> UserResponse:
    """Map a persisted user model into the auth response payload."""

    return UserResponse(
        id=str(user.id),
        email=user.email,
        username=user.username,
        role=user.role.value,
    )


def error_redirect_url(message: str) -> str:
    """Build a frontend error redirect URL with encoded message."""

    query = urlencode({"error": message})
    return f"{settings.FRONTEND_ERROR_REDIRECT_URL}?{query}"
