"""
Database operations for issue and comment records.
"""

from datetime import datetime
from uuid import UUID

from app.db.schemas.comment import Comment
from app.db.schemas.issue import Issue, IssueLabel, Priority, Status
from app.db.schemas.project import Project
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession


async def get_project_by_id(db: AsyncSession, project_id: str) -> Project | None:
    """Fetch a project by project_id."""
    result = await db.execute(select(Project).where(Project.project_id == project_id))
    return result.scalar_one_or_none()


async def get_issue_by_id(db: AsyncSession, issue_id: str) -> Issue | None:
    """Fetch an issue by ID."""
    try:
        iid = UUID(issue_id)
    except ValueError:
        return None
    result = await db.execute(select(Issue).where(Issue.id == iid))
    return result.scalar_one_or_none()


async def get_issue_by_title(db: AsyncSession, title: str) -> Issue | None:
    """Fetch issue by title."""
    result = await db.execute(select(Issue).where(Issue.title == title))
    return result.scalar_one_or_none()


async def get_issues_by_project(
    db: AsyncSession,
    project_id: str,
    *,
    status: Status | None = None,
    assignee_id: str | None = None,
    priority: Priority | None = None,
    label: str | None = None,
    created_at: datetime | None = None,
    updated_at: datetime | None = None,
) -> list[Issue]:
    """Fetch issues for a project with optional filters."""
    stmt = select(Issue).where(Issue.project_id == project_id)

    if status is not None:
        stmt = stmt.where(Issue.status == status)
    if priority is not None:
        stmt = stmt.where(Issue.priority == priority)
    if assignee_id is not None:
        try:
            stmt = stmt.where(Issue.assignee_id == UUID(assignee_id))
        except ValueError:
            return []
    if label is not None:
        label_subq = select(IssueLabel.issue_id).where(IssueLabel.label == label)
        stmt = stmt.where(Issue.id.in_(label_subq))
    if created_at is not None:
        stmt = stmt.where(Issue.created_at >= created_at)
    if updated_at is not None:
        stmt = stmt.where(Issue.updated_at >= updated_at)

    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_labels_for_issue(db: AsyncSession, issue_id: UUID) -> list[str]:
    """Fetch labels for a single issue."""
    result = await db.execute(select(IssueLabel).where(IssueLabel.issue_id == issue_id))
    return [row.label for row in result.scalars().all()]


async def get_labels_for_issues(
    db: AsyncSession, issue_ids: list[UUID]
) -> dict[UUID, list[str]]:
    """Fetch labels for multiple issues."""
    if not issue_ids:
        return {}
    result = await db.execute(
        select(IssueLabel).where(IssueLabel.issue_id.in_(issue_ids))
    )
    mapping: dict[UUID, list[str]] = {}
    for row in result.scalars().all():
        mapping.setdefault(row.issue_id, []).append(row.label)
    return mapping


async def create_issue(
    db: AsyncSession,
    *,
    issue_id: str,
    project_id: str,
    title: str,
    description: str | None,
    issue_type,
    priority,
    status,
    parent_id: str | None,
    reporter_id: str,
    reporter_name: str,
    assignee_id: str | None,
    assignee_name: str | None,
    due_date: datetime | None,
) -> Issue:
    """Create a new issue."""
    issue = Issue(
        issue_id=issue_id,
        project_id=project_id,
        title=title,
        description=description,
        issue_type=issue_type,
        priority=priority,
        status=status,
        parent_id=parent_id,
        reporter_id=UUID(reporter_id),
        reporter_name=reporter_name,
        assignee_id=UUID(assignee_id) if assignee_id else None,
        assignee_name=assignee_name,
        due_date=due_date,
    )
    db.add(issue)
    await db.flush()
    await db.refresh(issue)
    return issue


async def create_issue_labels(
    db: AsyncSession, issue_id: UUID, labels: list[str]
) -> None:
    """Attach labels to an issue."""
    for label in labels:
        db.add(IssueLabel(issue_id=issue_id, label=label))
    if labels:
        await db.flush()


async def get_comments_for_issue(
    db: AsyncSession,
    issue_id: UUID,
    *,
    limit: int,
    offset: int,
) -> list[Comment]:
    """Fetch paginated comments for an issue."""
    result = await db.execute(
        select(Comment)
        .where(Comment.issue_id == issue_id)
        .order_by(Comment.created_at.asc())
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all())


async def count_comments_for_issue(db: AsyncSession, issue_id: UUID) -> int:
    """Count comments for an issue."""
    result = await db.execute(
        select(func.count()).select_from(Comment).where(Comment.issue_id == issue_id)
    )
    return result.scalar_one()


async def increment_project_total_issues(db: AsyncSession, project_id: str) -> None:
    """
    Increment total_issues count for a project.
    """
    await db.execute(
        update(Project)
        .where(Project.project_id == project_id)
        .values(total_issues=Project.total_issues + 1)
    )
