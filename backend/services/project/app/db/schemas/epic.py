import enum
import uuid

from app.db.conn import Base
from sqlalchemy import Column, DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID


class Status(enum.Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class Epic(Base):
    __tablename__ = "epics"

    id = Column(UUID(as_uuid=True), default=uuid.uuid4, primary_key=True, index=True)
    title = Column(String, unique=True, index=True)
    description = Column(String)

    project_id = Column(UUID(as_uuid=True))
    status = Column(String)
    completions_criteria = Column(String)

    created_at = Column(DateTime(timezone=False), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=False), server_default=func.now(), onupdate=func.now()
    )
