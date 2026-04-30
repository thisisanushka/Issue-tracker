from uuid import UUID

from app.db.schemas.issue import Issue
from app.db.schemas.project import Project, ProjectMember
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession


async def get_user_projects(db: AsyncSession, user_id: UUID) -> list[Project]:
    result = await db.execute(
        select(Project.id, Project.title)
        .join(ProjectMember, ProjectMember.project_id == Project.id)
        .where(ProjectMember.user_id == user_id)
    )
    return list(result.scalars().all())


async def get_project_analytics(project_id: UUID, db: AsyncSession) -> dict:
    result = await db.execute(
        select(Project.id, Project.title).where(Project.id == project_id)
    )
    return dict(result.scalars().all())


# Analytics queries


async def get_total_issues_count(db: AsyncSession, project_id: str) -> int:
    """Get total count of all issues in a project (unfiltered)"""
    result = await db.execute(
        select(func.count(Issue.id)).where(Issue.project_id == project_id)
    )
    return result.scalar() or 0


async def get_issues_by_status(
    db: AsyncSession,
    project_id: str,
    epic_id: int | None = None,
    assignee_id: str | None = None,
) -> list[tuple[str, int]]:
    """Get count of issues grouped by status with optional filters"""
    query = select(Issue.status, func.count(Issue.id)).where(
        Issue.project_id == project_id
    )

    if epic_id is not None:
        query = query.where(Issue.parent_id == epic_id)
    if assignee_id is not None:
        query = query.where(Issue.assignee_id == assignee_id)

    query = query.group_by(Issue.status)
    result = await db.execute(query)
    return [(row[0].value, row[1]) for row in result.fetchall()]


async def get_issues_by_priority(
    db: AsyncSession,
    project_id: str,
    epic_id: int | None = None,
    assignee_id: str | None = None,
) -> list[tuple[str, int]]:
    """Get count of issues grouped by priority with optional filters"""
    query = select(Issue.priority, func.count(Issue.id)).where(
        Issue.project_id == project_id
    )

    if epic_id is not None:
        query = query.where(Issue.parent_id == epic_id)
    if assignee_id is not None:
        query = query.where(Issue.assignee_id == assignee_id)

    query = query.group_by(Issue.priority)
    result = await db.execute(query)
    return [(row[0].value, row[1]) for row in result.fetchall()]


async def get_issues_by_type(
    db: AsyncSession,
    project_id: str,
    epic_id: int | None = None,
    assignee_id: str | None = None,
) -> list[tuple[str, int]]:
    """Get count of issues grouped by issue_type with optional filters"""
    query = select(Issue.issue_type, func.count(Issue.id)).where(
        Issue.project_id == project_id
    )

    if epic_id is not None:
        query = query.where(Issue.parent_id == epic_id)
    if assignee_id is not None:
        query = query.where(Issue.assignee_id == assignee_id)

    query = query.group_by(Issue.issue_type)
    result = await db.execute(query)
    return [(row[0].value, row[1]) for row in result.fetchall()]


async def get_combined_analytics(
    db: AsyncSession,
    project_id: str,
    epic_id: int | None = None,
    assignee_id: str | None = None,
) -> list[tuple[str, str, str, int]]:
    """Get combined analytics:
    (status, priority, issue_type, count) with optional filters"""
    query = select(
        Issue.status, Issue.priority, Issue.issue_type, func.count(Issue.id)
    ).where(Issue.project_id == project_id)

    if epic_id is not None:
        query = query.where(Issue.parent_id == epic_id)
    if assignee_id is not None:
        query = query.where(Issue.assignee_id == assignee_id)

    query = query.group_by(Issue.status, Issue.priority, Issue.issue_type)
    result = await db.execute(query)
    return [
        (row[0].value, row[1].value, row[2].value, row[3]) for row in result.fetchall()
    ]
