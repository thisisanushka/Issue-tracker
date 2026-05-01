from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ProjectUserResponse(BaseModel):
    id: int
    project_id: str | None = None
    title: str
    created_at: datetime


class ListProjectResponse(BaseModel):
    projects: list[ProjectUserResponse]


class AnalyticsRequest(BaseModel):
    epic_id: int | None = None
    user_id: UUID | None = None


class BreakdownItem(BaseModel):
    """Single breakdown item: count for a specific status/priority/type"""

    name: str
    count: int


class CombinedAnalytics(BaseModel):
    """Combined analytics: status + priority + type with count"""

    status: str
    priority: str
    issue_type: str
    count: int


class AnalyticsResponse(BaseModel):
    """Complete analytics response for a project"""

    total_issues: int
    by_status: list[BreakdownItem]
    by_priority: list[BreakdownItem]
    by_type: list[BreakdownItem]
    combined: list[CombinedAnalytics]
