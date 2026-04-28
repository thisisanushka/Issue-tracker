"""
Issue routes: CRUD operations scoped to a project.
"""

from datetime import datetime
from typing import Annotated

from app.db.conn import get_db
from app.db.schemas.issue import Priority, Status
from app.models.issue import (
    CreateIssueRequest,
    IssueDetailResponse,
    IssueResponse,
    PaginatedCommentsResponse,
    UpdateIssueStatusRequest,
)
from app.service.issue_service import (
    create_new_issue,
    get_issue_detail,
    get_paginated_comments,
    list_issues,
    update_issue_status,
)
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/projects/{project_id}/issues", tags=["Issues"])
DbSession = Annotated[AsyncSession, Depends(get_db)]


@router.get("", response_model=list[IssueResponse])
async def get_issues(
    project_id: str,
    db: DbSession,
    status: Annotated[Status | None, Query()] = None,
    assignee_id: Annotated[str | None, Query()] = None,
    priority: Annotated[Priority | None, Query()] = None,
    label: Annotated[str | None, Query()] = None,
    created_at: Annotated[datetime | None, Query()] = None,
    updated_at: Annotated[datetime | None, Query()] = None,
):
    """Get all issues for a project."""
    return await list_issues(
        db,
        project_id,
        status=status,
        assignee_id=assignee_id,
        priority=priority,
        label=label,
        created_at=created_at,
        updated_at=updated_at,
    )


@router.post("/create", response_model=IssueResponse, status_code=201)
async def create_issue(
    project_id: str,
    body: CreateIssueRequest,
    db: DbSession,
):
    """Create a new issue."""
    return await create_new_issue(db, project_id, body)


@router.get("/{issue_id}", response_model=IssueDetailResponse)
async def get_issue(
    project_id: str,
    issue_id: str,
    db: DbSession,
    comment_limit: int = Query(default=10, ge=1, le=100),
    comment_offset: int = Query(default=0, ge=0),
):
    """Get issue details."""
    return await get_issue_detail(
        db,
        project_id,
        issue_id,
        comment_limit=comment_limit,
        comment_offset=comment_offset,
    )


@router.get("/{issue_id}/comment/{lim}", response_model=PaginatedCommentsResponse)
async def get_issue_comments(
    project_id: str,
    issue_id: str,
    lim: int = Path(ge=1, le=200),
    db: DbSession = None,
    offset: int = Query(default=0, ge=0),
):
    """Get issue comments."""
    return await get_paginated_comments(db, project_id, issue_id, lim, offset)


@router.patch("/{issue_id}", response_model=IssueResponse)
async def patch_issue_status(
    project_id: str,
    issue_id: str,
    body: UpdateIssueStatusRequest,
    db: DbSession,
):
    """Update issue status."""
    return await update_issue_status(db, project_id, issue_id, body)
