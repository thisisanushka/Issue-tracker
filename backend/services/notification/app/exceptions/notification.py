"""Notification domain exceptions for SMTP configuration and delivery."""

from app.exceptions.base import AppException


class NotificationDomainException(AppException):
    """Base notification-domain exception."""


class SMTPConfigurationException(NotificationDomainException):
    """Raised when SMTP settings are missing or invalid."""

    def __init__(self, message: str) -> None:
        super().__init__(message=message, status_code=500)


class SMTPDeliveryException(NotificationDomainException):
    """Raised when email cannot be sent through configured SMTP provider."""

    def __init__(self, message: str) -> None:
        super().__init__(message=message, status_code=502)
