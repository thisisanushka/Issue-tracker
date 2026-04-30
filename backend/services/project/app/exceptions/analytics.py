"""Analytics domain exceptions."""

from app.exceptions.base import AppException


class ProjectNotFound(AppException):
    """Raised when a project does not exist or is not accessible."""

    def __init__(self, project_id: str) -> None:
        super().__init__(
            message=f"Project '{project_id}' not found or not accessible",
            status_code=404,
        )


class AnalyticsDataError(AppException):
    """Raised when analytics data retrieval fails."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            message=f"Failed to fetch analytics: {detail}",
            status_code=500,
        )
