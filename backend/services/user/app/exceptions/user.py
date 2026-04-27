"""User domain exceptions scaffold for the user service.

Add user entity and profile-related exceptions in this module.

Simple example (for later use):

    from app.exceptions.base import AppException

    class UserDomainException(AppException):
        def __init__(self):
            super().__init__(message="...", status_code=404)
"""

from app.exceptions.base import AppException  # noqa: F401
