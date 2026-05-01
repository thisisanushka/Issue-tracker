"""Pydantic request/response schemas for comment domain.

These are the data contracts for HTTP communication.
"""

from datetime import UTC, datetime
from uuid import UUID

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


class CreateCommentRequest(BaseModel):
    """Request schema for creating a comment.

    Attributes:
        body: Comment text content (required)
    """

    body: str = Field(..., min_length=1, max_length=5000)

    model_config = ConfigDict(from_attributes=True)


class UpdateCommentRequest(BaseModel):
    """Request schema for updating a comment.

    Attributes:
        body: Updated comment text content (required)
    """

    body: str = Field(..., min_length=1, max_length=5000)

    model_config = ConfigDict(from_attributes=True)


class DeleteCommentRequest(BaseModel):
    """Request schema for soft deleting a comment.

    Attributes:
        comment_id: UUID of the comment to delete
    """

    comment_id: UUID

    model_config = ConfigDict(from_attributes=True)


class CommentResponse(BaseModel):
    """Response schema for a comment.

    Attributes:
        id: Unique comment identifier (UUID)
        project_id: Project identifier
        issue_id: Issue identifier (e.g., ABC-1)
        author_id: UUID of comment author
        body: Comment text (or "This comment was deleted" if deleted)
        deleted_at: Timestamp when comment was soft-deleted (null if not deleted)
        created_at: Creation timestamp
        updated_at: Last update timestamp
    """

    id: UUID
    project_id: str
    issue_id: str
    author_id: UUID
    author_name: str | None = None
    body: str
    deleted_at: datetime | None
    created_at: datetime
    updated_at: datetime

    @field_validator("deleted_at", "created_at", "updated_at", mode="before")
    @classmethod
    def normalize_timestamps(cls, v: object) -> datetime | None:
        """Normalize response timestamps to timezone-aware UTC."""
        return _normalize_to_utc_datetime(v)

    @field_serializer("deleted_at", "created_at", "updated_at", when_used="json")
    def serialize_timestamps(self, value: datetime | None) -> str | None:
        return _serialize_utc_datetime(value)

    model_config = ConfigDict(from_attributes=True)


class SearchMentionResponse(BaseModel):
    """Response schema for user mention search.

    Used for @mention autocomplete suggestions.

    Attributes:
        username: Username of the project member
        user_id: UUID of the user
    """

    username: str
    user_id: UUID

    model_config = ConfigDict(from_attributes=True)
