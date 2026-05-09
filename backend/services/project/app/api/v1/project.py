"""Project API routes for project management.

Endpoints:
- POST /project/create: Create a new project
- GET /project/list: List user's projects
- GET /project/{project_id}: Get project details
"""

from typing import Annotated

from app.core.dependencies import get_current_user_dep
from app.core.logger import logger
from app.db.conn import get_db
from app.exceptions.project import ProjectAccessDenied
from app.models.project import (
    AddMemberRequest,
    ProjectCreateRequest,
    ProjectDetailResponse,
    ProjectListResponse,
    ProjectMemberResponse,
)
from app.repo.issue_repo import get_issue_project_id_by_issue_key
from app.service.project_service import (
    add_member_to_project,
    create_project_service,
    get_project_detail,
    list_project_members_for_user,
    list_user_projects,
)
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["Project"])

# Type hints for dependencies
DbDep = Annotated[AsyncSession, Depends(get_db)]
CurrentUserDep = Annotated[dict, Depends(get_current_user_dep)]


@router.post(
    "/create",
    response_model=ProjectDetailResponse,
    status_code=201,
    summary="Create a new project",
)
async def create_project(
    payload: ProjectCreateRequest,
    current_user: CurrentUserDep,
    db: DbDep,
):
    """
    Create a new project.

    **Security:**
    - Auth required
    - Creator becomes OWNER automatically

    **Request:**
    - title: Project name (required)
    - description: Optional project description

    **Returns:**
    - 201 Created: Project details with generated project_id
    - 401 Unauthorized: Missing or invalid token

    **Example:**
    ```json
    POST /api/v1/project/create
    {
      "title": "Payment System",
      "description": "Handle transaction processing"
    }
    ```
    """
    return await create_project_service(db, current_user, payload)


@router.get(
    "/list",
    response_model=list[ProjectListResponse],
    summary="List user's projects",
)
async def list_projects(
    current_user: CurrentUserDep,
    db: DbDep,
):
    """
    Get all projects where the user is a member.

    **Security:**
    - Auth required
    - Returns only projects user is member of

    **Returns:**
    - 200 OK: List of projects
    - 401 Unauthorized: Missing or invalid token

    **Example:**
    ```json
    GET /api/v1/project/list
    ```
    """
    return await list_user_projects(db, current_user)


@router.get(
    "/issue/{issue_id}/location",
    summary="Resolve issue key to project id (for search / deep links)",
)
async def issue_project_location(
    issue_id: str,
    current_user: CurrentUserDep,
    db: DbDep,
):
    """
    Returns the project that owns this issue. Caller must be a member of that project.
    Used when search index rows omit project_id (legacy Meilisearch documents).
    """
    raw_key = issue_id.strip()
    project_id = await get_issue_project_id_by_issue_key(db, raw_key)
    if project_id is None:
        logger.warning(
            "issue_location: no DB row for issue_id={!r} "
            "(Meilisearch may be ahead of this DB "
            "or id mismatch)",
            raw_key,
        )
        raise HTTPException(
            status_code=404,
            detail="Issue not found in database —"
            " search index may be stale; re-run search seed "
            "or create the issue in this environment.",
        )
    try:
        await get_project_detail(db, project_id, current_user)
    except ProjectAccessDenied:
        logger.warning(
            "issue_location: access denied issue_id={!r} project_id={!r} user_sub={!r}",
            raw_key,
            project_id,
            str(current_user.get("sub")),
        )
        raise HTTPException(
            status_code=403,
            detail="You are not a member of the project that owns this issue.",
        ) from None

    return {"project_id": project_id, "issue_id": raw_key}


@router.get(
    "/{project_id}/members",
    response_model=list[ProjectMemberResponse],
    summary="List project members",
)
async def list_members(
    project_id: str,
    current_user: CurrentUserDep,
    db: DbDep,
):
    """Return members of a project for assignee pickers (caller must be a member)."""
    return await list_project_members_for_user(db, project_id, current_user)


@router.post(
    "/{project_id}/members",
    response_model=ProjectMemberResponse,
    status_code=201,
    summary="Add member to project",
)
async def add_member_endpoint(
    project_id: str,
    body: AddMemberRequest,
    current_user: CurrentUserDep,
    db: DbDep,
):
    """Add a user to the project. Caller must already be a member."""
    return await add_member_to_project(db, project_id, current_user, body)


@router.get(
    "/{project_id}",
    response_model=ProjectDetailResponse,
    summary="Get project details",
)
async def get_project(
    project_id: str,
    current_user: CurrentUserDep,
    db: DbDep,
):
    """
    Get project details with full information.

    **Security:**
    - Auth required
    - User must be a member of the project
    - Returns 404 if project not found OR user not a member (same response)

    **Path Parameters:**
    - project_id: Project identifier (e.g., "pay_1")

    **Returns:**
    - 200 OK: Complete project details
    - 401 Unauthorized: Missing or invalid token
    - 404 Not Found: Project doesn't exist or user not a member

    **Example:**
    ```json
    GET /api/v1/project/pay_1
    ```
    """
    return await get_project_detail(db, project_id, current_user)
