from typing import Annotated

from app.db.conn import get_db
from app.models.analytics import (
    AnalyticsRequest,
    AnalyticsResponse,
    ListProjectResponse,
)
from fastapi import APIRouter, Body, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.services.project.app.core.dependencies import get_current_user_dep
from backend.services.project.app.service.analytics import (
    get_analytics,
    get_project_list_for_user,
)

router = APIRouter(prefix="/projects", tags=["analytics"])

# dependencies
DbDep = Annotated[AsyncSession, Depends(get_db)]
CurrentUserDep = Annotated[dict, Depends(get_current_user_dep)]  # noqa : F401


@router.get("/u", response_model=ListProjectResponse)
async def get_project(current_user: CurrentUserDep, conn: DbDep = DbDep):
    try:
        data = await get_project_list_for_user(current_user, conn)
        return ListProjectResponse(projects=data)
    except Exception:
        ...


@router.get("/{project_id}/analytics")
async def get_project_analytics(
    project_id: str,
    body: Annotated[AnalyticsRequest, Body()],
    current_user: CurrentUserDep,
    conn: DbDep = DbDep,
) -> AnalyticsResponse:
    """Get analytics for a project with optional filters.

    Query Parameters:
        project_id: Project ID to get analytics for

    Request Body:
        epic_id: Optional epic ID to filter issues (single-level only)
        user_id: Optional user ID to filter issues by assignee

    Returns:
        AnalyticsResponse with total count and breakdowns by status/priority/type
    """
    data = await get_analytics(project_id, current_user, conn, body.model_dump())
    return data
