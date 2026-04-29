"""
Database-layer operations for issues.
"""

from app.db.schemas.comment import Comment
from app.db.schemas.issue import Issue, IssueLabel
from app.db.schemas.project import Project
from sqlalchemy import String as SAString
from sqlalchemy import cast, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession


async def get_project_by_id(db: AsyncSession, project_id: str):
    result = await db.execute(select(Project).where(Project.project_id == project_id))
    return result.scalar_one_or_none()


async def get_issues_by_project(db: AsyncSession, project_id: str):
    result = await db.execute(select(Issue).where(Issue.project_id == project_id))
    return list(result.scalars().all())


async def get_issues_filtered(
    db: AsyncSession,
    project_id: str,
    status=None,
    assignee=None,
    priority=None,
    label=None,
    created_at=None,
    updated_at=None,
):
    query = select(Issue).where(Issue.project_id == project_id)

    if status:
        query = query.where(Issue.status == status)
    if assignee:
        query = query.where(Issue.assignee_name == assignee)
    if priority:
        query = query.where(Issue.priority == priority)
    if created_at:
        query = query.where(Issue.created_at >= created_at)
    if updated_at:
        query = query.where(Issue.updated_at >= updated_at)
    if label:
        query = query.join(IssueLabel, IssueLabel.issue_id == Issue.issue_id).where(
            IssueLabel.label == label
        )

    result = await db.execute(query)
    return list(result.scalars().all())


async def get_issue_by_id(db: AsyncSession, project_id: str, issue_id: str):
    result = await db.execute(
        select(Issue).where(
            Issue.project_id == project_id,
            Issue.issue_id == issue_id,
        )
    )
    return result.scalar_one_or_none()


async def get_comments_for_issue(db, issue_id, limit=20, offset=0):
    count_result = await db.execute(
        select(func.count(Comment.id)).where(
            cast(Comment.issue_id, SAString) == issue_id
        )
    )
    total = count_result.scalar_one()

    result = await db.execute(
        select(Comment)
        .where(cast(Comment.issue_id, SAString) == issue_id)
        .offset(offset)
        .limit(limit)
    )
    return list(result.scalars().all()), total


async def create_issue(db, **kwargs):
    issue = Issue(**kwargs)
    db.add(issue)
    await db.flush()
    await db.refresh(issue)
    return issue


async def increment_project_total_issues(db, project_id: str):
    await db.execute(
        update(Project)
        .where(Project.project_id == project_id)
        .values(total_issues=Project.total_issues + 1)
    )


async def update_issue(db, issue, updates: dict):
    for key, value in updates.items():
        setattr(issue, key, value)
    await db.flush()
    await db.refresh(issue)
    return issue
