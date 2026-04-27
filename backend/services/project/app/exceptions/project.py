"""Project domain exceptions scaffold for the project service.

Add project entity and workspace-related exceptions in this module.

Simple example (for later use):

    from app.exceptions.base import AppException

    class ProjectDomainException(AppException):
        def __init__(self):
            super().__init__(message="...", status_code=404)
"""

from app.exceptions.base import AppException  # noqa: F401
