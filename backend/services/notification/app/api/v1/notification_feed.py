"""Read API for in-app notification list (latest for the signed-in user)."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from app.core.dependencies import get_current_user_dep
from app.db.conn import get_db
from app.repo.notification_repo import list_notifications_for_receiver
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


class NotificationItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    event_type: str
    sender_username: str | None
    receiver_username: str | None
    project_id: str | None
    issue_id: str | None
    comment_id: UUID | None
    delivery_status: str
    body: str | None
    created_at: datetime


@router.get("/notification", response_model=list[NotificationItem])
async def list_latest_notifications(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[dict, Depends(get_current_user_dep)],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[NotificationItem]:
    """Return the most recent notification rows for the authenticated user."""
    user_id = UUID(current_user["sub"])
    rows = await list_notifications_for_receiver(db, user_id, limit=limit)
    return [NotificationItem.model_validate(r) for r in rows]
