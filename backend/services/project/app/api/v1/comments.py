"""
Comment route handlers for the project service.

All routes share the prefix /api/v1/projects/{project_id}/issues/{issue_id}.

Route map
---------
POST   /{project_id}/issues/{issue_id}/comment                → create a new comment
PATCH  /{project_id}/issues/{issue_id}/comment                → update a comment
PATCH  /{project_id}/issues/{issue_id}/comment/del            → soft delete a comment
GET    /{project_id}/issues/{issue_id}/comment/{query}  → search users for mentions
"""

from typing import Annotated
from uuid import UUID

from app.core.dependencies import get_current_user_dep
from app.db.conn import get_db
from app.models.comment import (
    CommentResponse,
    CreateCommentRequest,
    DeleteCommentRequest,
    SearchMentionResponse,
    UpdateCommentRequest,
)
from app.service.comment_service import (
    create_new_comment,
    delete_existing_comment,
    search_mentions,
    update_existing_comment,
)
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="", tags=["Comments"])

ProjectIdParam = Annotated[
    str,
    Path(min_length=1, description="Project identifier"),
]
IssueIdParam = Annotated[
    str,
    Path(min_length=1, description="Issue identifier (e.g., ABC-1)"),
]
QueryParam = Annotated[
    str,
    Path(
        min_length=1, max_length=100, description="Username prefix for mention search"
    ),
]


@router.post(
    "/{project_id}/issues/{issue_id}/comment",
    response_model=CommentResponse,
    status_code=201,
    summary="Create Comment",
)
async def create_comment_endpoint(
    project_id: ProjectIdParam,
    issue_id: IssueIdParam,
    body: CreateCommentRequest,
    current_user: Annotated[dict, Depends(get_current_user_dep)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Create a new comment on an issue.

    Args:
        project_id: Project identifier
        issue_id: Issue identifier
        body: Comment creation request with body text
        current_user: Current authenticated user (from JWT)
        db: Database session

    Returns:
        Created comment with full details

    Raises:
        404: If project or issue not found
        401: If user is not authenticated
    """
    author_id = UUID(current_user["sub"])
    author_name: str | None = current_user.get("username")
    return await create_new_comment(
        db,
        project_id=project_id,
        issue_id=issue_id,
        author_id=author_id,
        author_name=author_name,
        body=body,
        current_user=current_user,
    )


@router.patch(
    "/{project_id}/issues/{issue_id}/comment",
    response_model=CommentResponse,
    summary="Update Comment",
)
async def update_comment_endpoint(
    project_id: ProjectIdParam,
    issue_id: IssueIdParam,
    comment_id: Annotated[UUID, Query(description="Comment UUID to update")],
    body: UpdateCommentRequest,
    current_user: Annotated[dict, Depends(get_current_user_dep)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Update an existing comment.

    Requires:
    - Comment exists
    - Current user is the comment author
    - Comment is not soft-deleted

    Args:
        project_id: Project identifier
        issue_id: Issue identifier
        comment_id: UUID of comment to update (query parameter)
        body: Update request with new body text
        current_user: Current authenticated user (from JWT)
        db: Database session

    Returns:
        Updated comment with new body

    Raises:
        404: If project, issue, or comment not found
        401: If user is not authenticated or not the author
        409: If comment is already deleted
    """
    author_id = UUID(current_user["sub"])
    return await update_existing_comment(
        db,
        project_id=project_id,
        issue_id=issue_id,
        comment_id=comment_id,
        author_id=author_id,
        body=body,
    )


@router.patch(
    "/{project_id}/issues/{issue_id}/comment/del",
    response_model=CommentResponse,
    summary="Soft Delete Comment",
)
async def delete_comment_endpoint(
    project_id: ProjectIdParam,
    issue_id: IssueIdParam,
    req: DeleteCommentRequest,
    current_user: Annotated[dict, Depends(get_current_user_dep)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Soft delete a comment.

    Replaces the comment body with "This comment was deleted" and
    sets deleted_at timestamp. The comment record remains in the database.

    Requires:
    - Comment exists
    - Current user is the comment author
    - Comment is not already soft-deleted

    Args:
        project_id: Project identifier
        issue_id: Issue identifier
        req: Delete request with comment_id
        current_user: Current authenticated user (from JWT)
        db: Database session

    Returns:
        Soft-deleted comment with body replaced

    Raises:
        404: If project, issue, or comment not found
        401: If user is not authenticated or not the author
        409: If comment is already deleted
    """
    author_id = UUID(current_user["sub"])
    return await delete_existing_comment(
        db,
        project_id=project_id,
        issue_id=issue_id,
        comment_id=req.comment_id,
        author_id=author_id,
    )


@router.get(
    "/{project_id}/issues/{issue_id}/comment/{query}",
    response_model=list[SearchMentionResponse],
    summary="Search Users for Mentions",
)
async def search_mention_users_endpoint(
    project_id: ProjectIdParam,
    issue_id: IssueIdParam,
    query: QueryParam,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Search for project members by username prefix for @mentions.

    Used for autocomplete in comment editors when user types @username.

    Args:
        project_id: Project identifier
        issue_id: Issue identifier (for context, though not used in search)
        query: Username prefix to search for (e.g., "sha" matches "shashank")
        db: Database session

    Returns:
        List of matching users with username and user_id

    Raises:
        404: If project not found
    """
    return await search_mentions(
        db,
        project_id=project_id,
        issue_id=issue_id,
        query=query,
    )
