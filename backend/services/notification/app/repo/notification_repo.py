"""Persistence helpers for notification rows."""

from collections.abc import Sequence
from uuid import UUID

from app.db.schemas.notification import Notification
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession


async def insert_notification_idempotent(
    db: AsyncSession,
    *,
    kafka_event_id: UUID,
    event_type: str,
    sender_id: UUID | None,
    sender_username: str | None,
    receiver_id: UUID | None,
    receiver_username: str | None,
    project_id: str | None,
    issue_id: str | None,
    comment_id: UUID | None,
    body: str,
) -> UUID | None:
    """
    Insert a pending notification row.

    Returns new row id, or None if duplicate event_id.
    """
    stmt = (
        insert(Notification)
        .values(
            kafka_event_id=kafka_event_id,
            event_type=event_type,
            sender_id=sender_id,
            sender_username=sender_username,
            receiver_id=receiver_id,
            receiver_username=receiver_username,
            project_id=project_id,
            issue_id=issue_id,
            comment_id=comment_id,
            body=body,
            delivery_status="PENDING",
        )
        .on_conflict_do_nothing(index_elements=["kafka_event_id"])
        .returning(Notification.id)
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def list_notifications_for_receiver(
    db: AsyncSession,
    receiver_id: UUID,
    *,
    limit: int,
) -> Sequence[Notification]:
    stmt = (
        select(Notification)
        .where(Notification.receiver_id == receiver_id)
        .order_by(Notification.created_at.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    return result.scalars().all()
