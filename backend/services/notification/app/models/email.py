"""Pydantic request/response models for email notification routes."""

from pydantic import BaseModel, Field


class SendEmailRequest(BaseModel):
    """Email delivery request"""

    to_email: str = Field(min_length=3, max_length=320)
    subject: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1, max_length=10_000)
    is_html: bool = False


class SendEmailResponse(BaseModel):
    """Email delivery response"""

    status: str
    message: str
