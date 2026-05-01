"""
Comment domain exceptions for the project service.

All exceptions inherit from AppException and are automatically handled
by the global exception handler to return structured HTTP responses.

HTTP Status Codes:
- 400 → Bad Request
- 401 → Unauthorized
- 404 → Not Found
- 409 → Conflict
"""

from app.exceptions.base import AppException

# ---------------------------------------------------------------------------
# Group 1 – Not Found (404)
# ---------------------------------------------------------------------------


class CommentNotFound(AppException):
    """Raised when a comment does not exist."""

    def __init__(self, comment_id: str) -> None:
        super().__init__(
            message=f"Comment '{comment_id}' not found",
            status_code=404,
        )


class IssueNotFound(AppException):
    """Raised when an issue does not exist."""

    def __init__(self, issue_id: str) -> None:
        super().__init__(
            message=f"Issue '{issue_id}' not found",
            status_code=404,
        )


class ProjectNotFound(AppException):
    """Raised when a project does not exist."""

    def __init__(self, project_id: str) -> None:
        super().__init__(
            message=f"Project '{project_id}' not found",
            status_code=404,
        )


# ---------------------------------------------------------------------------
# Group 2 – Unauthorized (401)
# ---------------------------------------------------------------------------


class CommentUnauthorized(AppException):
    """Raised when user is not the author of the comment."""

    def __init__(self) -> None:
        super().__init__(
            message="You are not authorized to modify this comment",
            status_code=403,
        )


# ---------------------------------------------------------------------------
# Group 3 – Conflict (409)
# ---------------------------------------------------------------------------


class CommentAlreadyDeleted(AppException):
    """Raised when trying to update or delete an already deleted comment."""

    def __init__(self) -> None:
        super().__init__(
            message="This comment has already been deleted",
            status_code=409,
        )
