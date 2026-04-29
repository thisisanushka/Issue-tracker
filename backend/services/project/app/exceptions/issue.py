"""
Issue domain exceptions for the project service.
"""

from app.exceptions.base import AppException


class IssueProjectNotFound(AppException):
    """Raised when the target project does not exist."""

    def __init__(self, project_id: str) -> None:
        super().__init__(
            message=f"Project '{project_id}' not found",
            status_code=404,
        )


class IssueNotFound(AppException):
    """Raised when the requested issue does not exist."""

    def __init__(self, issue_id: str) -> None:
        super().__init__(
            message=f"Issue '{issue_id}' not found",
            status_code=404,
        )
