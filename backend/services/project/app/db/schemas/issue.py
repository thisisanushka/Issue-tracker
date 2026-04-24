# Table issue_labels {
#   id uuid [primary key]
#   issue_id uuid
#   label varchar
# }

import enum
import uuid

from app.db.conn import Base
from sqlalchemy import Column, DateTime, String, func
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID


class IssueType(enum.Enum):
    BUG = "BUG"
    TASK = "TASK"
    STORY = "STORY"


class Status(enum.Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"
    FAILED = "FAILED"
    OVERDUE = "OVERDUE"


class Priority(enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class Issue(Base):
    __tablename__ = "issues"

    id = Column(UUID(as_uuid=True), default=uuid.uuid4, primary_key=True, index=True)
    project_id = Column(String, unique=True, index=True)
    epic_id = Column(String, unique=True, index=True)
    title = Column(String, unique=True, index=True)
    description = Column(String)

    issue_type = Column(SAEnum(IssueType), default=IssueType.TASK)
    status = Column(SAEnum(Status), default=Status.TODO)
    priority = Column(SAEnum(Priority), default=Priority.LOW)

    reporter_id = Column(UUID(as_uuid=True))
    reported_name = Column(String)
    assignee_id = Column(UUID(as_uuid=True))
    assignee_name = Column(String)

    due_date = Column(DateTime(timezone=False))

    created_at = Column(DateTime(timezone=False), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=False), server_default=func.now(), onupdate=func.now()
    )


class IssueLabel(Base):
    __tablename__ = "issue_labels"

    id = Column(UUID(as_uuid=True), default=uuid.uuid4, primary_key=True, index=True)
    issue_id = Column(UUID(as_uuid=True))
    label = Column(String)
