"""
Issue service layer.
"""

import re

from app.db.schemas.issue import Priority, Status
from app.exceptions.issue import IssueProjectNotFound
from app.models.issue import (
    CreateIssueRequest,
    IssueResponse,
)
from app.repo.issue_repo import (
    create_issue,
    get_project_by_id,
    increment_project_total_issues,
)
from sqlalchemy.ext.asyncio import AsyncSession


def _generate_issue_id(title: str, issue_number: int) -> str:
    letters = re.sub(r"[^a-zA-Z]", "", title)
    prefix = letters[:4].upper().ljust(4, "X")
    return f"{prefix}-{issue_number}"


async def create_new_issue(db: AsyncSession, project_id: str, body: CreateIssueRequest):
    project = await get_project_by_id(db, project_id)
    if project is None:
        raise IssueProjectNotFound(project_id=project_id)

    issue_number = project.total_issues + 1
    issue_id = _generate_issue_id(body.title, issue_number)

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

    return IssueResponse.model_validate(issue)
