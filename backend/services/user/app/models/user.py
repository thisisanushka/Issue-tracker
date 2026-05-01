"""Data models for user profile endpoints."""

from pydantic import BaseModel


class IssueMetrics(BaseModel):
    """Issue metric summary shown on the profile dashboard."""

    open: int
    in_progress: int
    done: int


class UserProfileResponse(BaseModel):
    """Response payload for the current authenticated user's profile."""

    id: str
    username: str
    email: str
    avatar: str | None
    projects_assigned: int
    issues_metrics: IssueMetrics


class UserSearchResult(BaseModel):
    """Lightweight user record returned by the search endpoint."""

    id: str
    username: str
    email: str
