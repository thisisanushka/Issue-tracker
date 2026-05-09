"""
Database operations for issues.
"""

from datetime import UTC, datetime
from uuid import UUID

from app.db.schemas.comment import Comment
from app.db.schemas.issue import Issue, IssueLabel
from app.db.schemas.project import Project, ProjectMember
from sqlalchemy import String as SAString
from sqlalchemy import cast, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession


def normalize_issue_key(issue_id: str) -> str:
    """Strip and normalize hyphens (Meilisearch / browsers may use Unicode dashes)."""
    if not issue_id:
        return ""
    s = issue_id.strip()
    for ch in ("\u2011", "\u2010", "\u2212"):  # NB hyphen, hyphen, minus sign
        s = s.replace(ch, "-")
    return s


async def get_project_by_id(db: AsyncSession, project_id: str) -> Project | None:
    """Fetch a project by ID."""
    result = await db.execute(select(Project).where(Project.project_id == project_id))
    return result.scalar_one_or_none()


async def get_issues_by_project(db: AsyncSession, project_id: str) -> list[Issue]:
    """Fetch all issues for a project."""
    result = await db.execute(select(Issue).where(Issue.project_id == project_id))
    return list(result.scalars().all())


async def get_issue_by_id(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
) -> Issue | None:
    """Fetch a single issue."""
    result = await db.execute(
        select(Issue).where(
            Issue.project_id == project_id,
            Issue.issue_id == issue_id,
        )
    )
    return result.scalar_one_or_none()


async def get_issue_project_id_by_issue_key(
    db: AsyncSession,
    issue_id: str,
) -> str | None:
    """Return parent project_id for an issue key (issue_id is unique)."""
    key = normalize_issue_key(issue_id)
    if not key:
        return None
    result = await db.execute(select(Issue.project_id).where(Issue.issue_id == key))
    found = result.scalar_one_or_none()
    if found is not None:
        return found
    # Meilisearch / URLs sometimes drift on casing
    result = await db.execute(
        select(Issue.project_id)
        .where(func.lower(Issue.issue_id) == func.lower(key))
        .limit(1)
    )
    return result.scalar_one_or_none()


async def get_issue_project_id_for_member(
    db: AsyncSession,
    issue_id: str,
    user_id: UUID,
) -> str | None:
    """Like global lookup, but only if the user is a member of the issue's project."""
    key = normalize_issue_key(issue_id)
    if not key:
        return None
    stmt = (
        select(Issue.project_id)
        .join(ProjectMember, ProjectMember.project_id == Issue.project_id)
        .where(Issue.issue_id == key, ProjectMember.user_id == user_id)
        .limit(1)
    )
    r = await db.execute(stmt)
    found = r.scalar_one_or_none()
    if found is not None:
        return found
    stmt_ci = (
        select(Issue.project_id)
        .join(ProjectMember, ProjectMember.project_id == Issue.project_id)
        .where(
            func.lower(Issue.issue_id) == func.lower(key),
            ProjectMember.user_id == user_id,
        )
        .limit(1)
    )
    r = await db.execute(stmt_ci)
    return r.scalar_one_or_none()


async def get_comments_for_issue(
    db: AsyncSession,
    issue_id: str,
) -> list[Comment]:
    """Fetch all comments for an issue ordered by creation time."""
    result = await db.execute(
        select(Comment)
        .where(cast(Comment.issue_id, SAString) == issue_id)
        .order_by(Comment.created_at)
    )
    return list(result.scalars().all())


async def create_issue(db: AsyncSession, **kwargs) -> Issue:
    """Create a new issue."""
    due_date = kwargs.get("due_date")
    if isinstance(due_date, datetime):
        if due_date.tzinfo is None:
            kwargs["due_date"] = due_date.replace(tzinfo=UTC)
        else:
            kwargs["due_date"] = due_date.astimezone(UTC)

    issue = Issue(**kwargs)
    db.add(issue)
    await db.flush()
    await db.refresh(issue)
    return issue


async def increment_project_total_issues(
    db: AsyncSession,
    project_id: str,
) -> None:
    """Increment total issues count."""
    await db.execute(
        update(Project)
        .where(Project.project_id == project_id)
        .values(total_issues=Project.total_issues + 1)
    )


async def update_issue(
    db: AsyncSession,
    issue: Issue,
    updates: dict,
) -> Issue:
    """Update issue fields."""
    for key, value in updates.items():
        setattr(issue, key, value)
    await db.flush()
    await db.refresh(issue)
    return issue


async def get_labels_for_issue(
    db: AsyncSession,
    issue_id: str,
) -> list[str]:
    """Fetch all labels for a single issue."""
    result = await db.execute(
        select(IssueLabel.label).where(IssueLabel.issue_id == issue_id)
    )
    return [row[0] for row in result.fetchall()]


async def get_labels_for_issues_batch(
    db: AsyncSession,
    issue_ids: list[str],
) -> dict[str, list[str]]:
    """Fetch labels for multiple issues in one query.
    Returns {issue_id: [label, ...]}."""
    if not issue_ids:
        return {}
    result = await db.execute(
        select(IssueLabel.issue_id, IssueLabel.label).where(
            IssueLabel.issue_id.in_(issue_ids)
        )
    )
    labels_map: dict[str, list[str]] = {issue_id: [] for issue_id in issue_ids}
    for row in result.fetchall():
        labels_map[row[0]].append(row[1])
    return labels_map
