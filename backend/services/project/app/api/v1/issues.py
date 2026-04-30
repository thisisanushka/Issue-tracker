"""
Issue route handlers for the project service.

All routes share the prefix /api/v1/{project_id}/issues.

Route map
---------
GET    /{project_id}/issues                        → list all issues for a project
POST   /{project_id}/issues/create                 → create a new issue
GET    /{project_id}/issues/{issue_id}             → get issue details with comments
GET    /{project_id}/issues/{issue_id}/comment/{lim} → get paginated comments (existing)
"""

from typing import Annotated

from app.db.conn import get_db
from app.models.issue import (
    CreateIssueRequest,
    IssueResponse,
    PaginatedCommentsResponse,
    UpdateIssueRequest,
)
from app.service.issue_service import (
    create_new_issue,
    get_all_issues,
    get_issue_detail,
    get_paginated_comments,
    update_issue_fields,
)
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["Issues"])

ProjectIdParam = Annotated[
    str,
    Path(min_length=1, description="Project identifier"),
]
IssueIdParam = Annotated[
    str,
    Path(min_length=1, description="Issue identifier"),
]
IssueCommentLimitParam = Annotated[
    int,
    Path(ge=1, le=100, description="Maximum number of comments to return"),
]
CommentLimitQueryParam = Annotated[
    int,
    Query(ge=1, le=100, description="Inline comments limit for issue detail"),
]
CommentOffsetQueryParam = Annotated[
    int,
    Query(ge=0, description="Pagination offset"),
]


@router.get(
    "/{project_id}/issues",
    response_model=list[IssueResponse],
    summary="List Project Issues",
)
async def list_issues(
    project_id: ProjectIdParam,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[IssueResponse]:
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
    db: Annotated[AsyncSession, Depends(get_db)],
) -> IssueResponse:
    """Create a new issue in the given project."""
    return await create_new_issue(db, project_id=project_id, body=body)


@router.get(
    "/{project_id}/issues/{issue_id}",
    response_model=IssueResponse,
    summary="Get Issue Details",
)
async def get_issue_endpoint(
    project_id: ProjectIdParam,
    issue_id: IssueIdParam,
    db: Annotated[AsyncSession, Depends(get_db)],
    comment_limit: CommentLimitQueryParam = 20,
    comment_offset: CommentOffsetQueryParam = 0,
) -> IssueResponse:
    """Return one issue with an inline page of comments."""
    return await get_issue_detail(
        db,
        project_id=project_id,
        issue_id=issue_id,
        comment_limit=comment_limit,
        comment_offset=comment_offset,
    )


@router.get(
    "/{project_id}/issues/{issue_id}/comment/{lim}",
    response_model=PaginatedCommentsResponse,
    summary="Get Issue Comments",
)
async def get_issue_comments(
    project_id: ProjectIdParam,
    issue_id: IssueIdParam,
    lim: IssueCommentLimitParam,
    db: Annotated[AsyncSession, Depends(get_db)],
    offset: CommentOffsetQueryParam = 0,
) -> PaginatedCommentsResponse:
    """Return paginated comments for a single issue."""
    return await get_paginated_comments(
        db,
        project_id=project_id,
        issue_id=issue_id,
        lim=lim,
        offset=offset,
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
    db: Annotated[AsyncSession, Depends(get_db)],
) -> IssueResponse:
    """Partially update issue fields."""
    return await update_issue_fields(
        db,
        project_id=project_id,
        issue_id=issue_id,
        body=body,
    )
