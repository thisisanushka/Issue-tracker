import uuid

from app.db.conn import Base
from sqlalchemy import Column, DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID


class Project(Base):
    __tablename__ = "projects"

    id = Column(UUID(as_uuid=True), default=uuid.uuid4, primary_key=True, index=True)
    title = Column(String, unique=True, index=True)
    description = Column(String)

    owner_id = Column(UUID(as_uuid=True))
    owner_username = Column(String)

    created_at = Column(DateTime(timezone=False), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=False), server_default=func.now(), onupdate=func.now()
    )
