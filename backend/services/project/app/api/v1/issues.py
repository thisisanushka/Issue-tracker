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
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/{project_id}/issues", tags=["Issues"])

DbSession = Annotated[AsyncSession, Depends(get_db)]


@router.get("", response_model=list[IssueResponse])
async def list_issues(
    project_id: str,
    db: DbSession,
) -> list[IssueResponse]:
    return await get_all_issues(db, project_id=project_id)


@router.post("/create", response_model=IssueResponse, status_code=201)
async def create_issue(
    project_id: str,
    body: CreateIssueRequest,
    db: DbSession,
) -> IssueResponse:
    return await create_new_issue(db, project_id=project_id, body=body)


@router.get("/{issue_id}", response_model=IssueResponse)
async def get_issue(
    project_id: str,
    issue_id: str,
    db: DbSession,
    comment_limit: int = Query(default=20, ge=1, le=100),
    comment_offset: int = Query(default=0, ge=0),
) -> IssueResponse:
    return await get_issue_detail(
        db,
        project_id=project_id,
        issue_id=issue_id,
        comment_limit=comment_limit,
        comment_offset=comment_offset,
    )


@router.get("/{issue_id}/comment/{lim}", response_model=PaginatedCommentsResponse)
async def get_issue_comments(
    project_id: str,
    issue_id: str,
    lim: int,
    db: DbSession,
    offset: int = Query(default=0, ge=0),
) -> PaginatedCommentsResponse:
    return await get_paginated_comments(
        db,
        project_id=project_id,
        issue_id=issue_id,
        lim=lim,
        offset=offset,
    )


@router.patch("/{issue_id}", response_model=IssueResponse)
async def patch_issue(
    project_id: str,
    issue_id: str,
    body: UpdateIssueRequest,
    db: DbSession,
) -> IssueResponse:
    return await update_issue_fields(
        db,
        project_id=project_id,
        issue_id=issue_id,
        body=body,
    )
