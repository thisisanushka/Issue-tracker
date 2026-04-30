from typing import Any
from uuid import UUID

from app.core.logger import logger as log
from app.exceptions.analytics import (
    AnalyticsDataError,
    ProjectNotFound,
)
from app.models.analytics import (
    AnalyticsResponse,
    BreakdownItem,
    CombinedAnalytics,
    ProjectUserResponse,
)
from app.repo.analytics_repo import (
    get_combined_analytics,
    get_issues_by_priority,
    get_issues_by_status,
    get_issues_by_type,
    get_total_issues_count,
    get_user_projects,
)
from app.repo.project_repo import get_project_by_id


async def get_project_list_for_user(current_user: dict, conn: Any) -> Any:
    """Fetch projects accessible to the current user.
    Args:
        current_user (dict): Authenticated user claims.
        conn (Any): Database connection/session.
    Returns:
        Any: List of projects accessible to the user.
    """
    user_id = current_user.get("sub")
    if not user_id:
        raise AnalyticsDataError("Missing authenticated user id")

    try:
        projects = await get_user_projects(conn, UUID(str(user_id)))
        project_list = [
            ProjectUserResponse.model_validate(project, from_attributes=True)
            for project in projects
        ]
        log.info(f"User {user_id} has access to projects: {project_list}")
        return project_list
    except Exception as e:
        log.error(f"Error fetching projects for user {user_id}: {e}")
        raise AnalyticsDataError("Unable to fetch user projects") from e


async def get_analytics(
    project_id: str,
    current_user: dict,
    conn: Any,
    filters: dict,
) -> AnalyticsResponse:
    """Fetch analytics data for a specific project.

    Args:
        project_id (str): ID of the project to fetch analytics for.
        current_user (dict): Authenticated user claims.
        conn (Any): Database connection/session.
        filters (dict): Filter options {epic_id, user_id}

    Returns:
        AnalyticsResponse: Complete analytics data for the project.
    """
    # Extract filters
    epic_id = filters.get("epic_id")
    user_id = filters.get("user_id")

    # Verify project exists
    project = await get_project_by_id(conn, project_id)
    if not project:
        log.warning(f"Project {project_id} not found")
        raise ProjectNotFound(project_id)

    try:
        # Get total count (unfiltered)
        total_issues = await get_total_issues_count(conn, project_id)

        # Get breakdowns by status, priority, and type (with filters)
        by_status_rows = await get_issues_by_status(
            conn, project_id, epic_id=epic_id, assignee_id=user_id
        )
        by_priority_rows = await get_issues_by_priority(
            conn, project_id, epic_id=epic_id, assignee_id=user_id
        )
        by_type_rows = await get_issues_by_type(
            conn, project_id, epic_id=epic_id, assignee_id=user_id
        )

        # Get combined analytics for frontend
        combined_rows = await get_combined_analytics(
            conn, project_id, epic_id=epic_id, assignee_id=user_id
        )

        # Convert to response models
        by_status = [
            BreakdownItem(name=name, count=count) for name, count in by_status_rows
        ]
        by_priority = [
            BreakdownItem(name=name, count=count) for name, count in by_priority_rows
        ]
        by_type = [
            BreakdownItem(name=name, count=count) for name, count in by_type_rows
        ]
        combined = [
            CombinedAnalytics(
                status=status, priority=priority, issue_type=issue_type, count=count
            )
            for status, priority, issue_type, count in combined_rows
        ]

        response = AnalyticsResponse(
            total_issues=total_issues,
            by_status=by_status,
            by_priority=by_priority,
            by_type=by_type,
            combined=combined,
        )

        log.info(
            f"Fetched analytics for project {project_id}. "
            f"Total: {total_issues}, Filters: epic_id={epic_id}, user_id={user_id}"
        )
        return response

    except Exception as e:
        log.error(f"Error fetching analytics for project {project_id}: {e}")
        raise AnalyticsDataError(str(e)) from e
