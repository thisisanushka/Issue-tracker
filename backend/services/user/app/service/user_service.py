"""User-facing application services for profile-related endpoints."""

from uuid import UUID

from app.core.security import parse_token_cookie
from app.models.user import IssueMetrics, UserProfileResponse
from app.repo.user_repo import get_user_by_id
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession


async def read_current_user_profile(
    db: AsyncSession,
    access_token: str | None,
) -> UserProfileResponse:
    """Resolve the authenticated user profile from the access token cookie."""

    payload = parse_token_cookie(access_token, expected_type="access")
    subject = payload.get("sub")
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token subject",
        )

    user = await get_user_by_id(db, UUID(subject))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return UserProfileResponse(
        id=str(user.id),
        username=user.username,
        email=user.email,
        role=user.role.value,
        avatar=user.avatar,
        projects_assigned=0,
        issues_metrics=IssueMetrics(open=0, in_progress=0, done=0),
    )
