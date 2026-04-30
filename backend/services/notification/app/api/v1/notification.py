"""Notification routes for SMTP email delivery."""

from app.models.email import SendEmailRequest, SendEmailResponse
from app.service.notification_service import send_notification_email
from fastapi import APIRouter

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.post("/send_email")
async def temp_send_email(body: SendEmailRequest) -> SendEmailResponse:
    """Send an email using the configured SMTP account.
    This endpoint is designed for internal usage only."""

    await send_notification_email(body)
    return SendEmailResponse(status="sent", message="Email sent successfully")
