"""
Issue route handlers for the project service.

All routes share the prefix /api/v1/{project_id}/issues.

Route map
---------
GET    /{project_id}/issues                        → list all issues for a project
POST   /{project_id}/issues/create                 → create a new issue
GET    /{project_id}/issues/{issue_id}             → get issue details with all comments
"""

from typing import Annotated

from app.core.dependencies import get_current_user_dep
from app.db.conn import get_db
from app.models.issue import (
    CreateIssueRequest,
    IssueResponse,
    UpdateIssueRequest,
)
from app.service.issue_service import (
    create_new_issue,
    get_all_issues,
    get_issue_detail,
    update_issue_fields,
)
from fastapi import APIRouter, Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="", tags=["Issues"])

ProjectIdParam = Annotated[
    str,
    Path(min_length=1, description="Project identifier"),
]
IssueIdParam = Annotated[
    str,
    Path(min_length=1, description="Issue identifier"),
]


@router.get(
    "/{project_id}/issues",
    response_model=list[IssueResponse],
    summary="Get All the Projects issues List Project Issues",
)
async def list_issues(
    project_id: ProjectIdParam,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Return all issues for the given project."""
    return await get_all_issues(db, project_id=project_id)


@router.post(
    "/{project_id}/issues/create",
    response_model=IssueResponse,
    status_code=201,
    summary="Create Issue",
)
async def create_issue_endpoint(
    project_id: ProjectIdParam,
    body: CreateIssueRequest,
    current_user: Annotated[dict, Depends(get_current_user_dep)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Create a new issue in the given project."""
    return await create_new_issue(
        db, project_id=project_id, body=body, current_user=current_user
    )


@router.get(
    "/{project_id}/issues/{issue_id}",
    response_model=IssueResponse,
    summary="Get Issue Details",
)
async def get_issue_endpoint(
    project_id: ProjectIdParam,
    issue_id: IssueIdParam,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Return one issue with all its comments."""
    return await get_issue_detail(
        db,
        project_id=project_id,
        issue_id=issue_id,
    )


@router.patch(
    "/{project_id}/issues/{issue_id}",
    response_model=IssueResponse,
    summary="Patch Issue",
)
async def patch_issue_endpoint(
    project_id: ProjectIdParam,
    issue_id: IssueIdParam,
    body: UpdateIssueRequest,
    current_user: Annotated[dict, Depends(get_current_user_dep)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Partially update issue fields."""
    return await update_issue_fields(
        db,
        project_id=project_id,
        issue_id=issue_id,
        body=body,
        current_user=current_user,
    )
