"""
Pydantic models for issue requests and responses.
"""

from datetime import datetime

from app.db.schemas.issue import IssueType, Priority, Status
from pydantic import BaseModel, Field


class CreateIssueRequest(BaseModel):
    """Request model for creating a new issue."""

    title: str
    description: str | None = None
    issue_type: IssueType = IssueType.TASK
    priority: Priority = Priority.LOW
    parent_id: str | None = None
    reporter_id: str
    reporter_name: str
    assignee_id: str | None = None
    assignee_name: str | None = None
    due_date: datetime | None = None
    labels: list[str] = Field(default_factory=list)


class UpdateIssueStatusRequest(BaseModel):
    """Request model for updating issue status."""

    status: Status


class CommentResponse(BaseModel):
    """Response model for comments."""

    id: str
    issue_id: str
    author_id: str
    body: str | None
    created_at: datetime
    updated_at: datetime


class IssueResponse(BaseModel):
    """Response model for issue summary."""

    id: str
    project_id: str
    parent_id: str | None
    title: str
    description: str | None
    issue_type: str
    status: str
    priority: str
    reporter_id: str
    reporter_name: str
    assignee_id: str | None
    assignee_name: str | None
    due_date: datetime | None
    created_at: datetime
    updated_at: datetime
    labels: list[str] = []


class IssueDetailResponse(IssueResponse):
    """Detailed issue response including comments."""

    comments: list[CommentResponse] = []
    total_comments: int = 0


class PaginatedCommentsResponse(BaseModel):
    """Paginated response for issue comments."""

    issue_id: str
    comments: list[CommentResponse]
    total: int
    limit: int
    offset: int
