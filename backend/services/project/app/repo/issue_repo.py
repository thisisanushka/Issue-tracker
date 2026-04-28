"""
Database operations for issue and comment records.
"""

from datetime import datetime
from uuid import UUID

from app.db.schemas.issue import Issue, Priority, Status
from app.db.schemas.project import Project
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def get_project_by_id(db: AsyncSession, project_id: str) -> Project | None:
    """Fetch a project by ID."""
    try:
        pid = UUID(project_id)
    except ValueError:
        return None

    result = await db.execute(select(Project).where(Project.id == pid))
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

    if status:
        stmt = stmt.where(Issue.status == status)
    if priority:
        stmt = stmt.where(Issue.priority == priority)

    result = await db.execute(stmt)
    return list(result.scalars().all())
