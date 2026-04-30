"""User profile routes."""

from typing import Annotated

from app.db.conn import get_db
from app.models.user import UserProfileResponse
from app.service.user_service import read_current_user_profile
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/user", tags=["User"])
DbSession = Annotated[AsyncSession, Depends(get_db)]


@router.get("/me", response_model=UserProfileResponse)
async def me(request: Request, db: DbSession) -> UserProfileResponse:
    """Return the authenticated user's profile information."""

    return await read_current_user_profile(db, request.cookies.get("access_token"))
