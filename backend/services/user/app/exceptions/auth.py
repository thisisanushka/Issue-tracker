"""Auth domain exceptions scaffold for the user service.

Add token, session, and OAuth-related exceptions in this module.

Simple example (for later use):

    from app.exceptions.base import AppException

    class AuthDomainException(AppException):
        def __init__(self):
            super().__init__(message="...", status_code=401)
"""

from app.exceptions.base import AppException  # noqa: F401
