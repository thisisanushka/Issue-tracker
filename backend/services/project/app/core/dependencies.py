"""FastAPI dependency helpers for authenticated routes."""

from typing import Any

from app.core.config import settings
from fastapi import HTTPException, Request, status


async def get_current_user_dep(request: Request) -> dict[str, Any]:
    """Return authenticated user claims from request context.

    Expected shape:
    `{"sub": "<uuid>", "username": "<name>", "email": "<email>"}`
    """
    user = getattr(request.state, "user", None)
    if not user:
        if settings.DEBUG:
            # Dev-only fallback — never active when DEBUG=False (production).
            user = {
                "sub": "00000000-0000-0000-0000-000000000001",
                "username": "dev_user",
                "email": "dev@example.com",
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unauthorized",
            )
    required_keys = {"sub", "username", "email"}
    if not required_keys.issubset(set(user.keys())):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized",
        )
    return user
