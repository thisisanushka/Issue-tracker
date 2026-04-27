"""Comment domain exceptions scaffold for the project service.

Add comment creation and moderation-related exceptions in this module.

Simple example (for later use):

    from app.exceptions.base import AppException

    class CommentDomainException(AppException):
        def __init__(self):
            super().__init__(message="...", status_code=400)
"""

from app.exceptions.base import AppException  # noqa: F401
