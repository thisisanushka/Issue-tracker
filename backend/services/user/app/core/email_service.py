"""SMTP email sender for transactional email delivery in the user service."""

import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formataddr

from app.core.config import settings
from app.core.logger import logger


def _tls_context() -> ssl.SSLContext:
    """Create a secure TLS context for SMTP connections."""
    context = ssl.create_default_context(purpose=ssl.Purpose.SERVER_AUTH)
    context.check_hostname = True
    context.verify_mode = ssl.CERT_REQUIRED
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    return context


def _smtp_from_value() -> str:
    """Build the formatted SMTP sender value."""
    from_email = settings.SMTP_FROM_EMAIL or settings.SMTP_USERNAME

    if not from_email:
        raise RuntimeError(
            "SMTP_FROM_EMAIL (or SMTP_USERNAME fallback) must be configured"
        )

    return formataddr((settings.SMTP_FROM_NAME, from_email))


def send_email(
    *,
    to_email: str,
    subject: str,
    body: str,
    is_html: bool = False,
) -> None:
    """Send one email using the configured SMTP transport mode."""
    message = EmailMessage()

    message["Subject"] = subject
    message["From"] = _smtp_from_value()
    message["To"] = to_email

    if is_html:
        message.add_alternative(body, subtype="html")
    else:
        message.set_content(body)

    logger.debug(
        "SMTP attempt | host={} port={} to={}",
        settings.SMTP_HOST,
        settings.SMTP_PORT,
        to_email,
    )

    try:
        if settings.SMTP_USE_TLS:
            with smtplib.SMTP_SSL(
                host=settings.SMTP_HOST,
                port=settings.SMTP_PORT,
                timeout=settings.SMTP_TIMEOUT_SECONDS,
                context=_tls_context(),
            ) as server:
                if settings.SMTP_USERNAME:
                    server.login(
                        settings.SMTP_USERNAME,
                        settings.SMTP_PASSWORD,
                    )

                server.send_message(message)

            logger.info(
                "Email sent | to={} subject={!r}",
                to_email,
                subject,
            )
            return

        with smtplib.SMTP(
            host=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            timeout=settings.SMTP_TIMEOUT_SECONDS,
        ) as server:
            if settings.SMTP_USE_STARTTLS:
                server.starttls(context=_tls_context())

            if settings.SMTP_USERNAME:
                server.login(
                    settings.SMTP_USERNAME,
                    settings.SMTP_PASSWORD,
                )

            server.send_message(message)

        logger.info(
            "Email sent | to={} subject={!r}",
            to_email,
            subject,
        )

    except (smtplib.SMTPException, OSError) as exc:
        logger.error(
            "SMTP delivery failed | to={} error={}",
            to_email,
            exc,
        )
        raise
