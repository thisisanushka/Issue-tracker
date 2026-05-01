"""
Pydantic request and response models for the issue domain.
"""

from datetime import UTC, datetime
from uuid import UUID

from app.db.schemas.issue import IssueType, Priority, Status
from pydantic import BaseModel, ConfigDict, Field, field_serializer, field_validator


def _normalize_to_utc_datetime(value: object) -> datetime | None:
    """Normalize datetime-like values to timezone-aware UTC datetimes."""
    if value is None:
        return None
    if isinstance(value, datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)
    return value


def _serialize_utc_datetime(value: datetime | None) -> str | None:
    """Serialize UTC datetime with a stable ISO-8601 Z suffix."""
    if value is None:
        return None
    normalized = _normalize_to_utc_datetime(value)
    if normalized is None:
        return None
    return normalized.isoformat().replace("+00:00", "Z")


class CreateIssueRequest(BaseModel):
    """Request body for creating a new issue."""

    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    issue_type: IssueType = IssueType.TASK
    priority: Priority | None = None
    reporter_id: UUID
    reporter_name: str
    assignee_id: UUID | None = None
    assignee_name: str | None = None
    parent_id: str | None = None
    due_date: datetime | None = None

    @field_validator("parent_id", mode="before")
    @classmethod
    def normalize_parent_id(cls, v: object) -> str | None:
        """
        Normalize parent_id to a clean string or None.

        Accepts empty/whitespace values as null so clients can omit parent links
        without triggering request validation errors.
        """
        if v is None:
            return None
        if isinstance(v, str):
            cleaned = v.strip()
            return cleaned or None
        return str(v)

    @field_validator("due_date", mode="before")
    @classmethod
    def normalize_due_date(cls, v: object) -> datetime | None:
        """
        Coerce incoming due_date to a timezone-aware UTC datetime.

        Supports ISO-8601 timestamps with offsets and naive timestamps.
        Naive values are treated as UTC to keep API behavior deterministic.
        """
        return _normalize_to_utc_datetime(v)


class UpdateIssueRequest(BaseModel):
    """Request body for updating an issue."""

    status: Status | None = None
    priority: Priority | None = None
    issue_type: IssueType | None = None
    assignee_id: UUID | None = None
    assignee_name: str | None = None
    description: str | None = None
    parent_id: str | None = None
    due_date: datetime | None = None

    @field_validator("parent_id", mode="before")
    @classmethod
    def normalize_parent_id(cls, v: object) -> str | None:
        """Normalize parent_id to a clean string or None."""
        if v is None:
            return None
        if isinstance(v, str):
            cleaned = v.strip()
            return cleaned or None
        return str(v)

    @field_validator("due_date", mode="before")
    @classmethod
    def normalize_due_date(cls, v: object) -> datetime | None:
        """Coerce due_date updates to timezone-aware UTC datetimes."""
        return _normalize_to_utc_datetime(v)


class CommentResponse(BaseModel):
    """Response model for a comment."""

    id: str
    issue_id: str
    author_id: str
    author_name: str | None = None
    body: str | None = None
    created_at: datetime | None
    updated_at: datetime | None

    @field_validator("id", "author_id", mode="before")
    @classmethod
    def convert_uuid_to_str(cls, v):
        """Convert UUID objects to their string representation."""
        if v is None:
            return v
        # Already a string
        if isinstance(v, str):
            return v
        return str(v)

    @field_validator("created_at", "updated_at", mode="before")
    @classmethod
    def normalize_timestamps(cls, v: object) -> datetime | None:
        """Normalize response timestamps to timezone-aware UTC."""
        return _normalize_to_utc_datetime(v)

    @field_serializer("created_at", "updated_at", when_used="json")
    def serialize_timestamps(self, value: datetime | None) -> str | None:
        return _serialize_utc_datetime(value)

    model_config = ConfigDict(from_attributes=True)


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
    labels: list[str] = []
    comments: list[CommentResponse] = []

    @field_validator("issue_type", "status", "priority", mode="before")
    @classmethod
    def convert_enum_to_str(cls, v):
        """Convert enum objects to their string values."""
        if v is None:
            return v
        # Handle enum objects
        if hasattr(v, "value"):
            return str(v.value)
        # Already a string
        if isinstance(v, str):
            return v
        return str(v)

    @field_validator("reporter_id", "assignee_id", mode="before")
    @classmethod
    def convert_uuid_to_str(cls, v):
        """Convert UUID objects to their string representation."""
        if v is None:
            return v
        # Already a string
        if isinstance(v, str):
            return v
        return str(v)

    @field_validator("due_date", "created_at", "updated_at", mode="before")
    @classmethod
    def normalize_timestamps(cls, v: object) -> datetime | None:
        """Normalize response timestamps to timezone-aware UTC."""
        return _normalize_to_utc_datetime(v)

    @field_serializer("due_date", "created_at", "updated_at", when_used="json")
    def serialize_timestamps(self, value: datetime | None) -> str | None:
        return _serialize_utc_datetime(value)

    model_config = ConfigDict(from_attributes=True)
