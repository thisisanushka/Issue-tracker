"""ORM model for outbound notification records (Kafka → email pipeline)."""

import uuid

from app.db.conn import Base
from sqlalchemy import Column, DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID


class Notification(Base):
    """
    One row per Kafka notification message (after idempotency insert).

    ``event_type`` is the Kafka event name, e.g. ``project.member_added``,
    ``issue.assigned``, ``issue.status_changed``, ``issue.priority_changed``,
    ``comment.user_mentioned``.
    """

    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=True), default=uuid.uuid4, primary_key=True, index=True)

    kafka_event_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        unique=True,
        index=True,
    )
    event_type = Column(String(128), nullable=False, index=True)

    sender_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    sender_username = Column(String(255), nullable=True)

    receiver_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    receiver_username = Column(String(255), nullable=True)
    receiver_email = Column(String(320), nullable=True)

    project_id = Column(String(64), nullable=True, index=True)
    issue_id = Column(String(64), nullable=True, index=True)
    comment_id = Column(UUID(as_uuid=True), nullable=True)

    delivery_status = Column(String(32), nullable=False, server_default="PENDING")
    body = Column(String(2000), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
