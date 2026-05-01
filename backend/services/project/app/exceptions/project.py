"""
Project domain exceptions for the project service.

All exceptions inherit from AppException and are automatically handled
by the global exception handler to return structured HTTP responses.

HTTP Status Codes:
- 404 → Not Found
"""

from app.exceptions.base import AppException


class ProjectNotFound(AppException):
    """Raised when a project does not exist."""

    def __init__(self, project_id: str) -> None:
        super().__init__(
            message=f"Project '{project_id}' not found",
            status_code=404,
        )


class ProjectAccessDenied(AppException):
    """Raised when the authenticated user is not a member of the project."""

    def __init__(self, project_id: str) -> None:
        super().__init__(
            message=f"Project '{project_id}' not found or access denied",
            status_code=404,
        )


class ProjectMemberAlreadyExists(AppException):
    """Raised when the user is already a member of the project."""

    def __init__(self, project_id: str, username: str) -> None:
        super().__init__(
            message=f"User '{username}' is already a member of project '{project_id}'",
            status_code=409,
        )
