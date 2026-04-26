"""User schema definitions used by authentication and authorization flows."""

import enum
import uuid

from app.db.conn import Base
from sqlalchemy import Column, DateTime, String, func
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID


class Role(enum.Enum):
    """Application roles assigned to user accounts."""

    DEVELOPER = "DEVELOPER"
    OWNER = "OWNER"


class User(Base):
    """Primary user table storing identity and profile information.

    Includes optional Google linkage fields used by OAuth sign-in.
    """

    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), default=uuid.uuid4, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)
    email = Column(String, unique=True, index=True)
    google_sub = Column(String, unique=True, index=True, nullable=True)
    avatar = Column(String)
    role = Column(SAEnum(Role), default=Role.DEVELOPER)

    created_at = Column(DateTime(timezone=False), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=False), server_default=func.now(), onupdate=func.now()
    )
