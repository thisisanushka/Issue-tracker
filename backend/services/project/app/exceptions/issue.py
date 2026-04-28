"""
Custom exception classes for issue-related errors.
"""

from app.exceptions.base import AppException


class IssueNotFoundError(AppException):
    """Raised when an issue is not found."""

    def __init__(self):
        super().__init__(message="Issue not found", status_code=404)


class ProjectNotFoundError(AppException):
    """Raised when a project is not found."""

    def __init__(self):
        super().__init__(message="Project not found", status_code=404)


class IssueTitleConflictError(AppException):
    """Raised when an issue with the same title already exists."""

    def __init__(self):
        super().__init__(
            message="An issue with this title already exists", status_code=409
        )


class IssueProjectMismatchError(AppException):
    """Raised when an issue does not belong to the given project."""

    def __init__(self):
        super().__init__(
            message="Issue does not belong to this project", status_code=404
        )


class InvalidProjectIdError(AppException):
    """Raised when project ID format is invalid."""

    def __init__(self):
        super().__init__(message="Invalid project ID format", status_code=422)
