"""Auth domain exceptions scaffold for the user service.

Add token, session, and OAuth-related exceptions in this module.

Simple example (for later use):

    from app.exceptions.base import AppException

    class AuthDomainException(AppException):
        def __init__(self):
            super().__init__(message="...", status_code=401)
"""

from app.exceptions.base import AppException


class InvalidCredentialsError(AppException):
    def __init__(self):
        super().__init__(message="Invalid credentials", status_code=401)


class PasswordNotSetError(AppException):
    def __init__(self):
        super().__init__(
            message="Account uses social login, no password set", status_code=401
        )


class InvalidOrExpiredTokenError(AppException):
    def __init__(self):
        super().__init__(message="Refresh token is invalid or expired", status_code=401)


class MissingRefreshTokenError(AppException):
    def __init__(self):
        super().__init__(message="Refresh token missing", status_code=401)
