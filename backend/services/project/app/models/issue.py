"""
Pydantic models for Issue APIs.

Defines request and response schemas used in issue creation.
"""

from datetime import datetime
from uuid import UUID

from app.db.schemas.issue import IssueType
from pydantic import BaseModel


class CreateIssueRequest(BaseModel):
    """
    Request schema for creating an issue.
    """

    title: str
    project_id: str
    description: str | None = None
    issue_type: IssueType = IssueType.TASK
    assignee_id: UUID | None = None
    assignee_name: str | None = None
    reporter_id: UUID
    reporter_name: str
    parent_id: str | None = None
    due_date: datetime | None = None


class IssueResponse(BaseModel):
    """
    Response schema returned after creating an issue.
    """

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
    due_date: datetime | None
    created_at: datetime | None

    class Config:
        from_attributes = True
