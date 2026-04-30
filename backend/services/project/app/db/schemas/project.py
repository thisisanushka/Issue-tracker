import enum
import uuid

from app.db.conn import Base
from sqlalchemy import Column, DateTime, Integer, String, func
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID


class ProjectRole(enum.Enum):
    OWNER = "OWNER"
    DEVELOPER = "DEVELOPER"


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    project_id = Column(String, unique=True, nullable=True, index=True)
    title = Column(String, index=True)
    description = Column(String)

    owner_id = Column(UUID(as_uuid=True))
    owner_username = Column(String)
    total_issues = Column(Integer, default=0)

    created_at = Column(DateTime(timezone=False), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=False), server_default=func.now(), onupdate=func.now()
    )


class ProjectMember(Base):
    __tablename__ = "project_members"

    id = Column(UUID(as_uuid=True), default=uuid.uuid4, primary_key=True, index=True)
    project_id = Column(String, index=True)

    user_id = Column(UUID(as_uuid=True), index=True)
    username = Column(String)
    user_email = Column(String)
    role = Column(SAEnum(ProjectRole), default=ProjectRole.DEVELOPER)

    created_at = Column(DateTime(timezone=False), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=False), server_default=func.now(), onupdate=func.now()
    )
