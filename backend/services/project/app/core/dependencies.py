"""FastAPI dependency helpers for authenticated routes."""

from functools import lru_cache
from typing import Any

import jwt
from app.core.config import settings
from fastapi import HTTPException, Request, status
from jwt import PyJWKClient


def _validate_claim_shape(user: dict[str, Any]) -> dict[str, Any]:
    required_keys = {"sub", "username", "email"}
    if not required_keys.issubset(set(user.keys())):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized",
        )
    return user


def _extract_access_token(request: Request) -> str | None:
    """Extract access token from Authorization header or cookie."""

    authorization = request.headers.get("authorization")
    if authorization:
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() == "bearer" and token:
            return token.strip()

    return request.cookies.get("access_token")


@lru_cache(maxsize=1)
def _jwks_client() -> PyJWKClient:
    """Create a cached JWKS client for user-service token verification."""

    return PyJWKClient(settings.USER_SERVICE_JWKS_URL)


def _decode_access_token(token: str) -> dict[str, Any]:
    """Decode and validate an access token against the user-service JWKS."""

    try:
        signing_key = _jwks_client().get_signing_key_from_jwt(token).key
        payload = jwt.decode(
            token,
            signing_key,
            algorithms=[settings.JWT_ALGORITHM],
            issuer=settings.JWT_EXPECTED_ISSUER,
            audience=settings.JWT_EXPECTED_AUDIENCE,
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
        ) from exc

    if payload.get("token_type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Expected access token",
        )

    user = {
        "sub": str(payload.get("sub", "")),
        "username": str(payload.get("username", "")),
        "email": str(payload.get("email", "")),
    }
    return _validate_claim_shape(user)


async def get_current_user_dep(request: Request) -> dict[str, Any]:
    """Return authenticated user claims by verifying JWT against JWKS.

    Expected shape:
    `{"sub": "<uuid>", "username": "<name>", "email": "<email>"}`
    """
    user = getattr(request.state, "user", None)
    if user is not None:
        return _validate_claim_shape(user)

    token = _extract_access_token(request)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing access token",
        )

    return _decode_access_token(token)
