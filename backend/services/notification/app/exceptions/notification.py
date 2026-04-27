"""Notification domain exceptions scaffold for the notification service.

Add delivery, channel, and template-related exceptions in this module.

Simple example (for later use):

    from app.exceptions.base import AppException

    class NotificationDomainException(AppException):
        def __init__(self):
            super().__init__(message="...", status_code=400)
"""

from app.exceptions.base import AppException  # noqa: F401
