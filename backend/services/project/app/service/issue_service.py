"""
Issue application services: list, create, retrieve, update.
"""

from app.core.config import settings
from app.core.logger import logger
from app.db.schemas.issue import Priority, Status
from app.exceptions.issue import (
    IssueEmptyUpdate,
    IssueNotFound,
    IssueParentNotFound,
    IssueProjectNotFound,
    IssueSelfReference,
)
from app.models.issue import (
    CommentResponse,
    CreateIssueRequest,
    IssueResponse,
    UpdateIssueRequest,
)
from app.repo.issue_repo import (
    create_issue,
    get_comments_for_issue,
    get_issue_by_id,
    get_issues_by_project,
    get_labels_for_issue,
    get_labels_for_issues_batch,
    get_project_by_id,
    increment_project_total_issues,
    update_issue,
)
from app.service.kafka_producer import kafka_producer, messaging_factory
from sqlalchemy.ext.asyncio import AsyncSession


def _generate_issue_id(project_id: str, issue_number: int) -> str:
    """Generate issue ID from project key and project-local sequence."""
    return f"{project_id}-{issue_number}"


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
    issue_ids = [issue.issue_id for issue in issues if issue.issue_id]
    labels_map = await get_labels_for_issues_batch(db, issue_ids)
    responses = [IssueResponse.model_validate(issue) for issue in issues]
    for response in responses:
        response.labels = labels_map.get(response.issue_id, [])
    return responses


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
    issue_id = _generate_issue_id(project_id, issue_number)

    if body.parent_id is not None:
        parent_issue = await get_issue_by_id(db, project_id, body.parent_id)
        if parent_issue is None:
            raise IssueParentNotFound(parent_id=body.parent_id, project_id=project_id)

    priority = body.priority if body.priority is not None else Priority.LOW

    issue = await create_issue(
        db,
        issue_id=issue_id,
        project_id=project_id,
        title=body.title,
        description=body.description,
        issue_type=body.issue_type,
        status=Status.TODO,
        priority=priority,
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

    try:
        event = messaging_factory(
            settings.KAFKA_EVENT_SEARCH_ISSUE_CREATED,
            {
                "issue_id": issue.issue_id,
                "title": issue.title,
                "description": issue.description,
            },
        )
        await kafka_producer.send(settings.KAFKA_TOPIC_SEARCH, event)
    except Exception as exc:
        logger.error("Failed to publish issue.created event: %s", exc)

    return IssueResponse.model_validate(issue)


async def get_issue_detail(
    db: AsyncSession,
    project_id: str,
    issue_id: str,
) -> IssueResponse:
    """
    Get issue details along with all comments.
    """
    issue = await get_issue_by_id(db, project_id, issue_id)
    if issue is None:
        raise IssueNotFound(issue_id=issue_id)

    comments = await get_comments_for_issue(db, issue_id)
    labels = await get_labels_for_issue(db, issue_id)

    response = IssueResponse.model_validate(issue)
    response.comments = [CommentResponse.model_validate(c) for c in comments]
    response.labels = labels
    return response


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

    if "parent_id" in updates:
        new_parent = updates["parent_id"]
        if new_parent is not None:
            if new_parent == issue_id:
                raise IssueSelfReference(issue_id=issue_id)
            parent_issue = await get_issue_by_id(db, project_id, new_parent)
            if parent_issue is None:
                raise IssueParentNotFound(parent_id=new_parent, project_id=project_id)

    issue = await update_issue(db, issue, updates)

    await db.commit()
    await db.refresh(issue)

    return IssueResponse.model_validate(issue)
