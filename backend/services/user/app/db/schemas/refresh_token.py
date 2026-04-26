"""Refresh token schema used for session rotation and revocation."""

import uuid

from app.db.conn import Base
from sqlalchemy import Column, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID


class RefreshToken(Base):
    """Stores refresh token lifecycle metadata for active sessions.

    Raw token values are never stored, only stable fingerprints and status.
    """

    __tablename__ = "refresh_tokens"

    id = Column(UUID(as_uuid=True), default=uuid.uuid4, primary_key=True, index=True)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    token_id = Column(String, unique=True, nullable=False, index=True)
    token_fingerprint = Column(String, unique=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=False), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=False),
        server_default=func.now(),
        onupdate=func.now(),
    )
