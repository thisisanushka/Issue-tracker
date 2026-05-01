"""User profile routes."""

from typing import Annotated

from app.core.security import parse_token_cookie
from app.db.conn import get_db
from app.models.user import UserProfileResponse, UserSearchResult
from app.repo.user_repo import search_users_by_username
from app.service.user_service import read_current_user_profile
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/user", tags=["User"])
DbSession = Annotated[AsyncSession, Depends(get_db)]


@router.get("/me", response_model=UserProfileResponse)
async def me(request: Request, db: DbSession) -> UserProfileResponse:
    """Return the authenticated user's profile information."""

    return await read_current_user_profile(db, request.cookies.get("access_token"))


@router.get("/search", response_model=list[UserSearchResult])
async def search_users(
    request: Request,
    db: DbSession,
    q: str = Query(..., min_length=1, max_length=100),
) -> list[UserSearchResult]:
    """Search users by username substring. Requires authentication."""
    parse_token_cookie(request.cookies.get("access_token"), expected_type="access")
    users = await search_users_by_username(db, q)
    return [
        UserSearchResult(id=str(u.id), username=u.username, email=u.email)
        for u in users
    ]
