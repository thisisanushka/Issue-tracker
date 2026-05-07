"""
Database operations for comments.
"""

from datetime import UTC, datetime
from uuid import UUID

from app.db.schemas.comment import Comment
from app.db.schemas.issue import Issue
from app.db.schemas.project import Project, ProjectMember
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession


async def get_project_by_id(db: AsyncSession, project_id: str) -> Project | None:
    """Fetch a project by ID."""
    result = await db.execute(select(Project).where(Project.project_id == project_id))
    return result.scalar_one_or_none()


async def get_issue_by_id(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
) -> Issue | None:
    """Fetch a single issue by project and issue ID."""
    result = await db.execute(
        select(Issue).where(
            and_(
                Issue.project_id == project_id,
                Issue.issue_id == issue_id,
            )
        )
    )
    return result.scalar_one_or_none()


async def create_comment(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
    author_id: UUID,
    author_name: str | None,
    body: str,
) -> Comment:
    """Create a new comment on an issue."""
    comment = Comment(
        project_id=project_id,
        issue_id=issue_id,
        author_id=author_id,
        author_name=author_name,
        body=body,
    )
    db.add(comment)
    await db.flush()
    await db.refresh(comment)
    return comment


async def get_comment_by_id(
    db: AsyncSession,
    comment_id: UUID,
) -> Comment | None:
    """Fetch a single comment by ID."""
    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    return result.scalar_one_or_none()


async def update_comment(
    db: AsyncSession,
    comment: Comment,
    body: str,
) -> Comment:
    """Update a comment's body."""
    comment.body = body
    comment.updated_at = datetime.now(UTC)
    await db.flush()
    await db.refresh(comment)
    return comment


async def soft_delete_comment(
    db: AsyncSession,
    comment: Comment,
    replacement_body: str,
) -> Comment:
    """Soft delete a comment by setting deleted_at and replacing body."""
    comment.deleted_at = datetime.now(UTC)
    comment.body = replacement_body
    comment.updated_at = datetime.now(UTC)
    await db.flush()
    await db.refresh(comment)
    return comment


async def search_users_for_mentions(
    db: AsyncSession,
    project_id: str,
    query: str,
    limit: int = 10,
) -> list[ProjectMember]:
    """
    Search for project members by username prefix for @mentions.

    Args:
        db: Database session
        project_id: Project identifier
        query: Prefix to search for (e.g., "sha" matches "shashank")
        limit: Maximum number of results

    Returns:
        List of matching project members
    """
    result = await db.execute(
        select(ProjectMember)
        .where(
            and_(
                ProjectMember.project_id == project_id,
                ProjectMember.username.ilike(f"{query}%"),
            )
        )
        .limit(limit)
    )
    return list(result.scalars().all())


async def get_project_members_by_usernames(
    db: AsyncSession,
    project_id: str,
    usernames: list[str],
) -> list[ProjectMember]:
    """Resolve @mention handles to project members (case-insensitive username match)."""
    if not usernames:
        return []
    lowered = [u.lower() for u in usernames]
    result = await db.execute(
        select(ProjectMember).where(
            and_(
                ProjectMember.project_id == project_id,
                func.lower(ProjectMember.username).in_(lowered),
            )
        )
    )
    return list(result.scalars().all())
