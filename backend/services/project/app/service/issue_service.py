"""
Issue application services: list, create, retrieve, update status.
"""

from datetime import datetime

from app.db.schemas.issue import Priority, Status
from app.exceptions.issue import (
    IssueNotFoundError,
    IssueProjectMismatchError,
    IssueTitleConflictError,
    ProjectNotFoundError,
)
from app.models.issue import (
    CommentResponse,
    CreateIssueRequest,
    IssueDetailResponse,
    IssueResponse,
    PaginatedCommentsResponse,
    UpdateIssueStatusRequest,
)
from app.repo.issue_repo import (
    count_comments_for_issue,
    create_issue,
    create_issue_labels,
    get_comments_for_issue,
    get_issue_by_id,
    get_issue_by_title,
    get_issues_by_project,
    get_labels_for_issue,
    get_labels_for_issues,
    get_project_by_id,
)
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession


def _build_issue_response(issue, labels: list[str]) -> IssueResponse:
    """Convert DB issue to response model."""
    return IssueResponse(
        id=str(issue.id),
        project_id=issue.project_id,
        parent_id=issue.parent_id,
        title=issue.title,
        description=issue.description,
        issue_type=issue.issue_type.value,
        status=issue.status.value,
        priority=issue.priority.value,
        reporter_id=str(issue.reporter_id),
        reporter_name=issue.reporter_name,
        assignee_id=str(issue.assignee_id) if issue.assignee_id else None,
        assignee_name=issue.assignee_name,
        due_date=issue.due_date,
        created_at=issue.created_at,
        updated_at=issue.updated_at,
        labels=labels,
    )


def _build_comment_response(comment) -> CommentResponse:
    """Convert DB comment to response model."""
    return CommentResponse(
        id=str(comment.id),
        issue_id=str(comment.issue_id),
        author_id=str(comment.author_id),
        body=comment.body,
        created_at=comment.created_at,
        updated_at=comment.updated_at,
    )


async def list_issues(
    db: AsyncSession,
    project_id: str,
    *,
    status: Status | None = None,
    assignee_id: str | None = None,
    priority: Priority | None = None,
    label: str | None = None,
    created_at: datetime | None = None,
    updated_at: datetime | None = None,
) -> list[IssueResponse]:
    """List all issues for a project."""
    if await get_project_by_id(db, project_id) is None:
        raise ProjectNotFoundError()

    issues = await get_issues_by_project(
        db,
        project_id,
        status=status,
        assignee_id=assignee_id,
        priority=priority,
        label=label,
        created_at=created_at,
        updated_at=updated_at,
    )
    labels_map = await get_labels_for_issues(db, [i.id for i in issues])
    return [_build_issue_response(i, labels_map.get(i.id, [])) for i in issues]


async def create_new_issue(
    db: AsyncSession,
    project_id: str,
    body: CreateIssueRequest,
) -> IssueResponse:
    """Create a new issue."""
    if await get_project_by_id(db, project_id) is None:
        raise ProjectNotFoundError()

    if await get_issue_by_title(db, body.title) is not None:
        raise IssueTitleConflictError()

    try:
        issue = await create_issue(
            db,
            project_id=project_id,
            title=body.title,
            description=body.description,
            issue_type=body.issue_type,
            priority=body.priority,
            status=Status.TODO,
            parent_id=body.parent_id,
            reporter_id=body.reporter_id,
            reporter_name=body.reporter_name,
            assignee_id=body.assignee_id,
            assignee_name=body.assignee_name,
            due_date=body.due_date,
        )
        await create_issue_labels(db, issue.id, body.labels)
        await db.commit()
    except IntegrityError as err:
        await db.rollback()
        raise IssueTitleConflictError() from err

    labels = await get_labels_for_issue(db, issue.id)
    return _build_issue_response(issue, labels)


async def get_issue_detail(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
    *,
    comment_limit: int = 10,
    comment_offset: int = 0,
) -> IssueDetailResponse:
    """Fetch issue details."""
    if await get_project_by_id(db, project_id) is None:
        raise ProjectNotFoundError()

    issue = await get_issue_by_id(db, issue_id)
    if issue is None:
        raise IssueNotFoundError()
    if issue.project_id != project_id:
        raise IssueProjectMismatchError()

    labels = await get_labels_for_issue(db, issue.id)
    comments = await get_comments_for_issue(
        db, issue.id, limit=comment_limit, offset=comment_offset
    )
    total_comments = await count_comments_for_issue(db, issue.id)

    base = _build_issue_response(issue, labels)
    return IssueDetailResponse(
        **base.model_dump(),
        comments=[_build_comment_response(c) for c in comments],
        total_comments=total_comments,
    )


async def get_paginated_comments(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
    limit: int,
    offset: int,
) -> PaginatedCommentsResponse:
    """Fetch paginated comments."""
    if await get_project_by_id(db, project_id) is None:
        raise ProjectNotFoundError()

    issue = await get_issue_by_id(db, issue_id)
    if issue is None:
        raise IssueNotFoundError()
    if issue.project_id != project_id:
        raise IssueProjectMismatchError()

    comments = await get_comments_for_issue(db, issue.id, limit=limit, offset=offset)
    total = await count_comments_for_issue(db, issue.id)

    return PaginatedCommentsResponse(
        issue_id=str(issue.id),
        comments=[_build_comment_response(c) for c in comments],
        total=total,
        limit=limit,
        offset=offset,
    )


async def update_issue_status(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
    body: UpdateIssueStatusRequest,
) -> IssueResponse:
    """Update issue status."""
    if await get_project_by_id(db, project_id) is None:
        raise ProjectNotFoundError()

    issue = await get_issue_by_id(db, issue_id)
    if issue is None:
        raise IssueNotFoundError()
    if issue.project_id != project_id:
        raise IssueProjectMismatchError()

    issue.status = body.status
    await db.flush()
    await db.refresh(issue)
    await db.commit()

    labels = await get_labels_for_issue(db, issue.id)
    return _build_issue_response(issue, labels)
