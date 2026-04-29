"""
Issue domain exceptions for the project service.

All exceptions inherit from AppException and are automatically handled
by the global exception handler to return structured HTTP responses.

HTTP Status Codes:
- 400 → Bad Request
- 404 → Not Found
- 409 → Conflict
- 422 → Unprocessable Entity
"""

from app.db.schemas.issue import Status
from app.exceptions.base import AppException

# ---------------------------------------------------------------------------
# Group 1 – Not Found (404)
# ---------------------------------------------------------------------------


class IssueProjectNotFound(AppException):
    """
    Raised when a project does not exist.

    Triggered when an API/service tries to access a project
    that is not present in the database.
    """

    def __init__(self, project_id: str) -> None:
        super().__init__(
            message=f"Project '{project_id}' not found",
            status_code=404,
        )


class IssueNotFound(AppException):
    """
    Raised when an issue does not exist in a given project.
    """

    def __init__(self, issue_id: str) -> None:
        super().__init__(
            message=f"Issue '{issue_id}' not found",
            status_code=404,
        )


class IssueParentNotFound(AppException):
    """
    Raised when parent issue does not exist in the project.
    """

    def __init__(self, parent_id: str, project_id: str) -> None:
        super().__init__(
            message=f"Parent issue '{parent_id}' not found in project '{project_id}'",
            status_code=404,
        )


class IssueCommentNotFound(AppException):
    """
    Raised when a comment is not found for a given issue.
    """

    def __init__(self, comment_id: str, issue_id: str) -> None:
        super().__init__(
            message=f"Comment '{comment_id}' not found for issue '{issue_id}'",
            status_code=404,
        )


# ---------------------------------------------------------------------------
# Group 2 – Conflict (409)
# ---------------------------------------------------------------------------


class IssueDuplicateTitle(AppException):
    """
    Raised when creating an issue with a duplicate title.
    """

    def __init__(self, title: str) -> None:
        super().__init__(
            message=f"An issue with title '{title}' already exists",
            status_code=409,
        )


class IssueTerminalStateUpdate(AppException):
    """
    Raised when trying to update a closed/terminal issue.

    Terminal states:
    - SUCCESS
    - OBSOLETE
    """

    TERMINAL_STATES = frozenset({Status.SUCCESS, Status.OBSOLETE})

    def __init__(self, issue_id: str, current_status: Status) -> None:
        super().__init__(
            message=(
                f"Issue '{issue_id}' is in terminal state "
                f"'{current_status.value}' and cannot be modified"
            ),
            status_code=409,
        )


# ---------------------------------------------------------------------------
# Group 3 – Bad Request (400)
# ---------------------------------------------------------------------------


class IssueEmptyUpdate(AppException):
    """
    Raised when PATCH request contains no fields to update.
    """

    def __init__(self, issue_id: str) -> None:
        super().__init__(
            message=f"Update body for issue '{issue_id}' contains no fields to modify",
            status_code=400,
        )


class IssueSelfReference(AppException):
    """
    Raised when an issue references itself as its parent.
    """

    def __init__(self, issue_id: str) -> None:
        super().__init__(
            message=f"Issue '{issue_id}' cannot reference itself as its parent",
            status_code=400,
        )


class IssueAssigneeMismatch(AppException):
    """
    Raised when assignee_id and assignee_name are inconsistent.
    """

    def __init__(self) -> None:
        super().__init__(
            message=(
                "assignee_id and assignee_name must both be provided or both omitted"
            ),
            status_code=400,
        )


class IssueReporterMismatch(AppException):
    """
    Raised when reporter_id and reporter_name are inconsistent.
    """

    def __init__(self) -> None:
        super().__init__(
            message="reporter_id and reporter_name must both be provided together",
            status_code=400,
        )


class IssueCircularParentReference(AppException):
    """
    Raised when parent hierarchy creates a cycle.
    """

    def __init__(self, issue_id: str, parent_id: str) -> None:
        super().__init__(
            message=(
                f"Setting parent of '{issue_id}' to '{parent_id}' "
                f"creates a circular reference"
            ),
            status_code=400,
        )


# ---------------------------------------------------------------------------
# Group 4 – Unprocessable Entity (422)
# ---------------------------------------------------------------------------

ALLOWED_STATUS_TRANSITIONS = {
    Status.TODO: frozenset({Status.IN_PROGRESS, Status.BLOCKED, Status.OBSOLETE}),
    Status.IN_PROGRESS: frozenset(
        {
            Status.IN_REVIEW,
            Status.BLOCKED,
            Status.FAILED,
            Status.SUCCESS,
            Status.OVERDUE,
        }
    ),
    Status.IN_REVIEW: frozenset(
        {Status.IN_PROGRESS, Status.SUCCESS, Status.FAILED, Status.BLOCKED}
    ),
    Status.BLOCKED: frozenset({Status.TODO, Status.IN_PROGRESS}),
    Status.FAILED: frozenset({Status.TODO, Status.IN_PROGRESS, Status.OBSOLETE}),
    Status.OVERDUE: frozenset({Status.IN_PROGRESS, Status.OBSOLETE}),
    Status.SUCCESS: frozenset(),
    Status.OBSOLETE: frozenset(),
}


class IssueInvalidStatusTransition(AppException):
    """
    Raised when a status transition is not allowed.
    """

    def __init__(self, issue_id: str, from_status: Status, to_status: Status) -> None:
        allowed = ALLOWED_STATUS_TRANSITIONS.get(from_status, frozenset())
        allowed_str = ", ".join(s.value for s in allowed) if allowed else "none"

        super().__init__(
            message=(
                f"Cannot transition issue '{issue_id}' "
                f"from '{from_status.value}' to '{to_status.value}'. "
                f"Allowed transitions: {allowed_str}"
            ),
            status_code=422,
        )


class IssueInvalidFilterValue(AppException):
    """
    Raised when a filter query parameter has an invalid value.
    """

    def __init__(self, field: str, value: str, valid_options: list[str]) -> None:
        super().__init__(
            message=(
                f"Invalid value '{value}' for filter '{field}'. "
                f"Valid options: {', '.join(valid_options)}"
            ),
            status_code=422,
        )


class IssueInvalidPaginationParams(AppException):
    """
    Raised when pagination parameters are invalid.
    """

    def __init__(self, lim: int | None = None, offset: int | None = None) -> None:
        parts = []
        if lim is not None:
            parts.append(f"lim={lim}")
        if offset is not None:
            parts.append(f"offset={offset}")

        detail = ", ".join(parts)

        super().__init__(
            message=(
                f"Invalid pagination params: {detail}. "
                f"lim must be >= 1 and offset must be >= 0"
            ),
            status_code=422,
        )


class IssueTitleNoAlphaChars(AppException):
    """
    Raised when title contains no alphabetic characters.
    """

    def __init__(self, title: str) -> None:
        super().__init__(
            message=f"Title '{title}' must contain at least one alphabetic character",
            status_code=422,
        )


class IssueTypeChangeNotAllowed(AppException):
    """
    Raised when attempting to change issue_type after creation.
    """

    def __init__(self, issue_id: str, current_type: str, requested_type: str) -> None:
        super().__init__(
            message=(
                f"Cannot change issue_type of '{issue_id}' "
                f"from '{current_type}' to '{requested_type}'. "
                f"issue_type is immutable after creation"
            ),
            status_code=422,
        )
