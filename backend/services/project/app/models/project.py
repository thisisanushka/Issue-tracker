"""Pydantic request/response schemas for project API.

These are the data contracts for HTTP communication.
"""

from datetime import UTC, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_serializer, field_validator


def _normalize_to_utc_datetime(value: object) -> datetime:
    """Normalize datetime-like values to timezone-aware UTC datetimes."""
    if isinstance(value, datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)
    return value


def _serialize_utc_datetime(value: datetime) -> str:
    """Serialize UTC datetime with a stable ISO-8601 Z suffix."""
    return _normalize_to_utc_datetime(value).isoformat().replace("+00:00", "Z")


class ProjectCreateRequest(BaseModel):
    """Request schema for creating a new project.

    Attributes:
        title: Project name (required)
        description: Optional project description
    """

    title: str
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)


class ProjectListResponse(BaseModel):
    """Response schema for listing projects (lightweight).

    Used in GET /project/list to return summary information.

    Attributes:
        project_id: Generated project identifier (e.g., "pay_1")
        title: Project name
        owner_username: Username of project owner
        total_issues: Count of issues in project
        created_at: Creation timestamp
    """

    project_id: str
    title: str
    owner_username: str
    total_issues: int
    created_at: datetime

    @field_validator("created_at", mode="before")
    @classmethod
    def normalize_created_at(cls, v: object) -> datetime:
        return _normalize_to_utc_datetime(v)

    @field_serializer("created_at", when_used="json")
    def serialize_created_at(self, value: datetime) -> str:
        return _serialize_utc_datetime(value)

    model_config = ConfigDict(from_attributes=True)


class ProjectDetailResponse(BaseModel):
    """Response schema for project details (full info).

    Used in GET /project/{project_id} and POST /project/create.

    Attributes:
        project_id: Generated project identifier
        title: Project name
        description: Project description
        owner_id: UUID of project owner
        owner_username: Username of project owner
        total_issues: Count of issues in project
        created_at: Creation timestamp
        updated_at: Last update timestamp
    """

    project_id: str
    title: str
    description: str | None
    owner_id: UUID
    owner_username: str
    total_issues: int
    created_at: datetime
    updated_at: datetime

    @field_validator("created_at", "updated_at", mode="before")
    @classmethod
    def normalize_timestamps(cls, v: object) -> datetime:
        return _normalize_to_utc_datetime(v)

    @field_serializer("created_at", "updated_at", when_used="json")
    def serialize_timestamps(self, value: datetime) -> str:
        return _serialize_utc_datetime(value)

    model_config = ConfigDict(from_attributes=True)


class ProjectMemberResponse(BaseModel):
    """Response schema for project members.

    Attributes:
        user_id: UUID of the member
        username: Member's username
        user_email: Member's email
        role: Member's role (OWNER or DEVELOPER)
    """

    user_id: UUID
    username: str
    user_email: str
    role: str

    model_config = ConfigDict(from_attributes=True)


class AddMemberRequest(BaseModel):
    """Request body for adding a user to a project."""

    user_id: UUID
    username: str
    user_email: str = ""
