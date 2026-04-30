"""Notification application services for email delivery workflows."""

import asyncio

from app.core.logger import logger
from app.models.email import SendEmailRequest
from app.service.email_service import send_email


async def send_notification_email(payload: SendEmailRequest) -> None:
    """Send an email without blocking the event loop."""

    logger.info(
        "Dispatching email notification | to={} subject={!r}",
        payload.to_email,
        payload.subject,
    )

    await asyncio.to_thread(
        send_email,
        to_email=payload.to_email,
        subject=payload.subject,
        body=payload.body,
        is_html=payload.is_html,
    )

    logger.debug("Email notification dispatched | to={}", payload.to_email)
