import enum
import uuid

from app.db.conn import Base
from sqlalchemy import Column, DateTime, String, func
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID


class NotifacationType(enum.Enum):
    ISSUE_ASSIGNED = "ISSUE_ASSIGNED"
    ISSUE_UPDATED = "ISSUE_UPDATED"
    ISSUE_COMMENTED = "ISSUE_COMMENTED"


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=True), default=uuid.uuid4, primary_key=True, index=True)
    sender_id = Column(UUID(as_uuid=True), nullable=False)
    sender_username = Column(String)
    receiver_id = Column(UUID(as_uuid=True), nullable=False)
    receiver_username = Column(String)
    body = Column(String)
    type = Column(SAEnum(NotifacationType), nullable=False)
    avatar = Column(String)
    created_at = Column(DateTime(timezone=False), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=False), server_default=func.now(), onupdate=func.now()
    )
