"""User domain exceptions scaffold for the user service.

Add user entity and profile-related exceptions in this module.

Simple example (for later use):

    from app.exceptions.base import AppException

    class UserDomainException(AppException):
        def __init__(self):
            super().__init__(message="...", status_code=404)
"""

from app.exceptions.base import AppException


class EmailAlreadyRegisteredError(AppException):
    def __init__(self):
        super().__init__(message="Email already registered", status_code=409)


class UserNotFoundError(AppException):
    def __init__(self):
        super().__init__(message="User not found", status_code=404)


class UsernameAlreadyTakenError(AppException):
    def __init__(self):
        super().__init__(message="Username already taken", status_code=409)
