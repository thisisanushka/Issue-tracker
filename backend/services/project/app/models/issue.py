"""
Pydantic request and response models for the issue domain.
"""

from datetime import datetime
from uuid import UUID

from app.db.schemas.issue import IssueType, Priority, Status
from pydantic import BaseModel, Field


class CreateIssueRequest(BaseModel):
    """Request body for creating a new issue."""

    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    issue_type: IssueType = IssueType.TASK
    reporter_id: UUID
    reporter_name: str
    assignee_id: UUID | None = None
    assignee_name: str | None = None
    parent_id: str | None = None
    due_date: datetime | None = None


class UpdateIssueRequest(BaseModel):
    """Request body for updating an issue."""

    status: Status | None = None
    priority: Priority | None = None
    assignee_id: UUID | None = None
    assignee_name: str | None = None
    description: str | None = None
    due_date: datetime | None = None


class CommentResponse(BaseModel):
    """Response model for a comment."""

    id: str
    issue_id: str
    author_id: str
    body: str
    created_at: datetime | None
    updated_at: datetime | None

    class Config:
        from_attributes = True


class IssueResponse(BaseModel):
    """Response model for an issue."""

    issue_id: str
    project_id: str
    title: str
    description: str | None
    issue_type: str
    status: str
    priority: str
    reporter_id: str | None
    reporter_name: str | None
    assignee_id: str | None
    assignee_name: str | None
    parent_id: str | None
    due_date: datetime | None
    created_at: datetime | None
    updated_at: datetime | None
    comments: list[CommentResponse] = []

    class Config:
        from_attributes = True


class PaginatedCommentsResponse(BaseModel):
    """Paginated comments response."""

    issue_id: str
    total: int
    limit: int
    offset: int
    comments: list[CommentResponse]
