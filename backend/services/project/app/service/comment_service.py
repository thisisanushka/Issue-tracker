"""
Comment application services: create, read, update, delete, and mention search.
"""

from typing import Any
from uuid import UUID

from app.core.config import settings
from app.core.logger import logger
from app.exceptions.comment import (
    CommentAlreadyDeleted,
    CommentNotFound,
    CommentUnauthorized,
    IssueNotFound,
    ProjectNotFound,
)
from app.models.comment import (
    CommentResponse,
    CreateCommentRequest,
    SearchMentionResponse,
    UpdateCommentRequest,
)
from app.repo.comment_repo import (
    create_comment,
    get_comment_by_id,
    get_issue_by_id,
    get_project_by_id,
    get_project_members_by_usernames,
    search_users_for_mentions,
    soft_delete_comment,
    update_comment,
)
from app.service.mention_parse import extract_mention_handles
from app.service.notification_events import publish_notification
from sqlalchemy.ext.asyncio import AsyncSession

# Business-rule constants — single source of truth, not scattered in repo layer
_DELETED_COMMENT_BODY = "This comment was deleted"
_MENTION_SEARCH_LIMIT = 10


def _actor_from_user(current_user: dict[str, Any]) -> dict[str, str]:
    return {
        "user_id": str(current_user["sub"]),
        "username": current_user.get("username", ""),
        "email": current_user.get("email", ""),
    }


async def create_new_comment(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
    author_id: UUID,
    author_name: str | None,
    body: CreateCommentRequest,
    current_user: dict[str, Any],
) -> CommentResponse:
    """
    Create a new comment on an issue.

    Validates:
    - Project exists
    - Issue exists and belongs to project
    - Author is authenticated

    Raises:
        ProjectNotFound: If project doesn't exist
        IssueNotFound: If issue doesn't exist in project
    """
    # Validate project exists
    project = await get_project_by_id(db, project_id)
    if project is None:
        raise ProjectNotFound(project_id=project_id)

    # Validate issue exists and belongs to project
    issue = await get_issue_by_id(db, project_id, issue_id)
    if issue is None:
        raise IssueNotFound(issue_id=issue_id)

    # Create comment
    comment = await create_comment(
        db,
        project_id=project_id,
        issue_id=issue_id,
        author_id=author_id,
        author_name=author_name,
        body=body.body,
    )

    await db.commit()
    await db.refresh(comment)

    logger.info(
        "USER_ACTION | user_id='%s' created comment on issue '%s' in project '%s'",
        author_id,
        issue_id,
        project_id,
    )

    handles = extract_mention_handles(body.body)
    members = await get_project_members_by_usernames(db, project_id, handles)
    actor = _actor_from_user(current_user)
    project_payload = {"project_id": project_id, "title": project.title or ""}
    issue_payload = {"issue_id": issue.issue_id, "title": issue.title or ""}
    snippet = (body.body[:200] + "...") if len(body.body) > 200 else body.body

    for m in members:
        if m.user_id == author_id:
            continue
        mention_email = (m.user_email or "").strip()
        await publish_notification(
            settings.KAFKA_EVENT_NOTIFICATION_COMMENT_MENTION,
            {
                "actor": actor,
                "project": project_payload,
                "issue": issue_payload,
                "comment": {
                    "comment_id": str(comment.id),
                    "body_snippet": snippet,
                },
                "mentioned_user": {
                    "user_id": str(m.user_id),
                    "username": m.username,
                },
                "recipient": {
                    "user_id": str(m.user_id),
                    "username": m.username,
                    "email": mention_email,
                },
            },
        )

    return CommentResponse.model_validate(comment)


async def update_existing_comment(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
    comment_id: UUID,
    author_id: UUID,
    body: UpdateCommentRequest,
) -> CommentResponse:
    """
    Update an existing comment.

    Validates:
    - Project exists
    - Issue exists and belongs to project
    - Comment exists and belongs to issue/project
    - Comment is not deleted
    - Current user is comment author

    Raises:
        ProjectNotFound: If project doesn't exist
        IssueNotFound: If issue doesn't exist
        CommentNotFound: If comment doesn't exist
        CommentAlreadyDeleted: If comment is deleted
        CommentUnauthorized: If user is not the author
    """
    # Validate project exists
    project = await get_project_by_id(db, project_id)
    if project is None:
        raise ProjectNotFound(project_id=project_id)

    # Validate issue exists
    issue = await get_issue_by_id(db, project_id, issue_id)
    if issue is None:
        raise IssueNotFound(issue_id=issue_id)

    # Get comment
    comment = await get_comment_by_id(db, comment_id)
    if comment is None:
        raise CommentNotFound(comment_id=str(comment_id))

    # Validate comment belongs to this project and issue
    if comment.project_id != project_id or comment.issue_id != issue_id:
        raise CommentNotFound(comment_id=str(comment_id))

    # Validate comment is not deleted
    if comment.deleted_at is not None:
        raise CommentAlreadyDeleted()

    # Validate authorization
    if comment.author_id != author_id:
        raise CommentUnauthorized()

    # Update comment
    comment = await update_comment(db, comment, body.body)

    await db.commit()
    await db.refresh(comment)

    logger.info(
        "USER_ACTION | user_id='%s' updated comment '%s' on issue '%s'",
        author_id,
        comment_id,
        issue_id,
    )

    return CommentResponse.model_validate(comment)


async def delete_existing_comment(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
    comment_id: UUID,
    author_id: UUID,
) -> CommentResponse:
    """
    Soft delete a comment.

    Validates:
    - Project exists
    - Issue exists and belongs to project
    - Comment exists and belongs to issue/project
    - Comment is not already deleted
    - Current user is comment author

    Raises:
        ProjectNotFound: If project doesn't exist
        IssueNotFound: If issue doesn't exist
        CommentNotFound: If comment doesn't exist
        CommentAlreadyDeleted: If comment is already deleted
        CommentUnauthorized: If user is not the author
    """
    # Validate project exists
    project = await get_project_by_id(db, project_id)
    if project is None:
        raise ProjectNotFound(project_id=project_id)

    # Validate issue exists
    issue = await get_issue_by_id(db, project_id, issue_id)
    if issue is None:
        raise IssueNotFound(issue_id=issue_id)

    # Get comment
    comment = await get_comment_by_id(db, comment_id)
    if comment is None:
        raise CommentNotFound(comment_id=str(comment_id))

    # Validate comment belongs to this project and issue
    if comment.project_id != project_id or comment.issue_id != issue_id:
        raise CommentNotFound(comment_id=str(comment_id))

    # Validate comment is not already deleted
    if comment.deleted_at is not None:
        raise CommentAlreadyDeleted()

    # Validate authorization
    if comment.author_id != author_id:
        raise CommentUnauthorized()

    # Soft delete comment
    comment = await soft_delete_comment(db, comment, _DELETED_COMMENT_BODY)

    await db.commit()
    await db.refresh(comment)

    logger.info(
        "USER_ACTION | user_id='%s' deleted comment '%s' on issue '%s'",
        author_id,
        comment_id,
        issue_id,
    )

    return CommentResponse.model_validate(comment)


async def search_mentions(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
    query: str,
) -> list[SearchMentionResponse]:
    """
    Search for users to mention by username prefix.

    Used for @mention autocomplete in comment editors.

    Args:
        db: Database session
        project_id: Project identifier
        query: Username prefix to search for

    Returns:
        List of matching users with their usernames and IDs

    Raises:
        ProjectNotFound: If project doesn't exist
    """
    # Validate project exists
    project = await get_project_by_id(db, project_id)
    if project is None:
        raise ProjectNotFound(project_id=project_id)

    issue = await get_issue_by_id(db, project_id, issue_id)
    if issue is None:
        raise IssueNotFound(issue_id=issue_id)

    # Clean up query
    query = query.strip().lower()
    if not query:
        return []

    # Search for matching members
    members = await search_users_for_mentions(
        db, project_id, query, limit=_MENTION_SEARCH_LIMIT
    )

    return [
        SearchMentionResponse(
            username=member.username,
            user_id=member.user_id,
        )
        for member in members
    ]
