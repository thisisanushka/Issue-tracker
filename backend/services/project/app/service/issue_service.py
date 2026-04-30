"""
Issue application services: list, create, retrieve, update.
"""

import re

from app.core.logger import logger
from app.db.schemas.issue import Priority, Status
from app.exceptions.issue import (
    IssueEmptyUpdate,
    IssueNotFound,
    IssueParentNotFound,
    IssueProjectNotFound,
)
from app.models.issue import (
    CommentResponse,
    CreateIssueRequest,
    IssueResponse,
    PaginatedCommentsResponse,
    UpdateIssueRequest,
)
from app.repo.issue_repo import (
    create_issue,
    get_comments_for_issue,
    get_issue_by_id,
    get_issues_by_project,
    get_project_by_id,
    increment_project_total_issues,
    update_issue,
)
from sqlalchemy.ext.asyncio import AsyncSession


def _generate_issue_id(title: str, issue_number: int) -> str:
    """
    Generate a readable issue ID from title.

    Example:
        "Fix login bug" → FIXL-1
    """
    letters = re.sub(r"[^a-zA-Z]", "", title)
    prefix = letters[:4].upper().ljust(4, "X")
    return f"{prefix}-{issue_number}"


async def get_all_issues(
    db: AsyncSession,
    project_id: str,
) -> list[IssueResponse]:
    """
    Get all issues for a project.

    Raises:
        IssueProjectNotFound if project doesn't exist.
    """
    project = await get_project_by_id(db, project_id)
    if project is None:
        raise IssueProjectNotFound(project_id=project_id)

    issues = await get_issues_by_project(db, project_id)
    return [IssueResponse.model_validate(issue) for issue in issues]


async def create_new_issue(
    db: AsyncSession,
    project_id: str,
    body: CreateIssueRequest,
) -> IssueResponse:
    """
    Create a new issue and log user action.
    """
    project = await get_project_by_id(db, project_id)

    if project is None:
        raise IssueProjectNotFound(project_id=project_id)

    issue_number = (project.total_issues or 0) + 1
    issue_id = _generate_issue_id(body.title, issue_number)

    if body.parent_id is not None:
        parent_issue = await get_issue_by_id(db, project_id, body.parent_id)
        if parent_issue is None:
            raise IssueParentNotFound(parent_id=body.parent_id, project_id=project_id)

    issue = await create_issue(
        db,
        issue_id=issue_id,
        project_id=project_id,
        title=body.title,
        description=body.description,
        issue_type=body.issue_type,
        status=Status.TODO,
        priority=Priority.LOW,
        reporter_id=body.reporter_id,
        reporter_name=body.reporter_name,
        assignee_id=body.assignee_id,
        assignee_name=body.assignee_name,
        parent_id=body.parent_id,
        due_date=body.due_date,
    )

    await increment_project_total_issues(db, project_id)

    await db.commit()
    await db.refresh(issue)

    logger.info(
        "USER_ACTION | user='%s' (id=%s) created issue '%s'",
        body.reporter_name,
        body.reporter_id,
        issue_id,
    )

    return IssueResponse.model_validate(issue)


async def get_issue_detail(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
    comment_limit: int,
    comment_offset: int,
) -> IssueResponse:
    """
    Get issue details along with comments.
    """
    issue = await get_issue_by_id(db, project_id, issue_id)
    if issue is None:
        raise IssueNotFound(issue_id=issue_id)

    comments, _ = await get_comments_for_issue(
        db,
        issue_id,
        limit=comment_limit,
        offset=comment_offset,
    )

    response = IssueResponse.model_validate(issue)
    response.comments = [CommentResponse.model_validate(c) for c in comments]
    return response


async def get_paginated_comments(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
    lim: int,
    offset: int,
) -> PaginatedCommentsResponse:
    """
    Get paginated comments for an issue.
    """
    issue = await get_issue_by_id(db, project_id, issue_id)
    if issue is None:
        raise IssueNotFound(issue_id=issue_id)

    comments, total = await get_comments_for_issue(
        db,
        issue_id,
        limit=lim,
        offset=offset,
    )

    return PaginatedCommentsResponse(
        issue_id=issue_id,
        total=total,
        limit=lim,
        offset=offset,
        comments=[CommentResponse.model_validate(c) for c in comments],
    )


async def update_issue_fields(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
    body: UpdateIssueRequest,
) -> IssueResponse:
    """
    Update issue fields partially.
    """
    issue = await get_issue_by_id(db, project_id, issue_id)
    if issue is None:
        raise IssueNotFound(issue_id=issue_id)

    updates = body.model_dump(exclude_unset=True)
    if not updates:
        raise IssueEmptyUpdate(issue_id=issue_id)

    issue = await update_issue(db, issue, updates)

    await db.commit()
    await db.refresh(issue)

    return IssueResponse.model_validate(issue)
