"""Issue domain exceptions scaffold for the project service.

Add issue lifecycle and assignment-related exceptions in this module.

Simple example (for later use):

    from app.exceptions.base import AppException

    class IssueDomainException(AppException):
        def __init__(self):
            super().__init__(message="...", status_code=400)
"""

from app.exceptions.base import AppException  # noqa: F401
