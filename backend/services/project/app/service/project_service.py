"""Service layer for project business logic."""

from typing import Any
from uuid import UUID

from app.core.config import settings
from app.core.logger import logger
from app.db.schemas.project import Project, ProjectMember, ProjectRole
from app.exceptions.project import (
    ProjectAccessDenied,
    ProjectMemberAlreadyExists,
    ProjectNotFound,
)
from app.models.project import (
    AddMemberRequest,
    ProjectCreateRequest,
    ProjectDetailResponse,
    ProjectListResponse,
    ProjectMemberResponse,
)
from app.repo.project_repo import (
    add_member,
    create_project_in_db,
    get_membership,
    get_project_by_id,
    get_user_projects,
    list_project_members,
)
from app.service.kafka_producer import kafka_producer, messaging_factory
from app.service.notification_events import publish_notification
from sqlalchemy.ext.asyncio import AsyncSession


def _generate_project_id(title: str, row_id: int) -> str:
    clean_title = "".join(title.split())
    prefix = (clean_title[:3] or "PRJ").upper()
    return f"{prefix}-{row_id}"


async def create_project_service(
    db: AsyncSession,
    current_user: dict[str, Any],
    payload: ProjectCreateRequest,
) -> ProjectDetailResponse:
    user_id = UUID(str(current_user["sub"]))
    project = Project(
        project_id=None,
        title=payload.title,
        description=payload.description or "",
        owner_id=user_id,
        owner_username=current_user["username"],
        total_issues=0,
    )

    await create_project_in_db(db, project)
    await db.flush()

    # id is now the autoincrement PK — Postgres populates it after flush()
    project.project_id = _generate_project_id(project.title, project.id)

    owner_member = ProjectMember(
        project_id=project.project_id,
        user_id=user_id,
        username=current_user.get("username", ""),
        user_email=current_user.get("email", ""),
        role=ProjectRole.OWNER,
    )
    await add_member(db, owner_member)

    await db.commit()
    await db.refresh(project)

    try:
        event = messaging_factory(
            settings.KAFKA_EVENT_SEARCH_PROJECT_CREATED,
            {
                "project_id": project.project_id,
                "title": project.title,
                "description": project.description,
            },
        )
        await kafka_producer.send(settings.KAFKA_TOPIC_SEARCH, event)
    except Exception as exc:
        logger.error("Failed to publish project.index event: %s", exc)

    return ProjectDetailResponse.model_validate(project, from_attributes=True)


async def list_user_projects(
    db: AsyncSession, current_user: dict[str, Any]
) -> list[ProjectListResponse]:
    user_id = UUID(str(current_user["sub"]))
    projects = await get_user_projects(db, user_id)
    return [
        ProjectListResponse.model_validate(p, from_attributes=True) for p in projects
    ]


async def list_project_members_for_user(
    db: AsyncSession, project_id: str, current_user: dict[str, Any]
) -> list[ProjectMemberResponse]:
    """Return all members of a project if the current user is a member."""
    user_id = UUID(str(current_user["sub"]))
    project = await get_project_by_id(db, project_id)
    if not project:
        raise ProjectNotFound(project_id=project_id)

    membership = await get_membership(db, project_id, user_id)
    if not membership:
        raise ProjectAccessDenied(project_id=project_id)

    rows = await list_project_members(db, project_id)
    return [
        ProjectMemberResponse(
            user_id=m.user_id,
            username=m.username,
            user_email=m.user_email or "",
            role=m.role.value,
        )
        for m in rows
    ]


async def add_member_to_project(
    db: AsyncSession,
    project_id: str,
    current_user: dict[str, Any],
    body: AddMemberRequest,
) -> ProjectMemberResponse:
    """Add a user to a project. Caller must already be a member."""
    caller_id = UUID(str(current_user["sub"]))

    project = await get_project_by_id(db, project_id)
    if not project:
        raise ProjectNotFound(project_id=project_id)

    caller_membership = await get_membership(db, project_id, caller_id)
    if not caller_membership:
        raise ProjectAccessDenied(project_id=project_id)

    existing = await get_membership(db, project_id, body.user_id)
    if existing:
        raise ProjectMemberAlreadyExists(project_id=project_id, username=body.username)

    member = ProjectMember(
        project_id=project_id,
        user_id=body.user_id,
        username=body.username,
        user_email=body.user_email,
        role=ProjectRole.DEVELOPER,
    )
    await add_member(db, member)
    await db.commit()
    await db.refresh(member)

    added_email = (member.user_email or "").strip()
    await publish_notification(
        settings.KAFKA_EVENT_NOTIFICATION_MEMBER_ADDED,
        {
            "actor": {
                "user_id": str(current_user["sub"]),
                "username": current_user.get("username", ""),
                "email": current_user.get("email", ""),
            },
            "member": {
                "user_id": str(member.user_id),
                "username": member.username,
            },
            "recipient": {
                "user_id": str(member.user_id),
                "username": member.username,
                "email": added_email,
            },
            "project": {
                "project_id": project_id,
                "title": project.title or "",
            },
            "role": member.role.value,
        },
    )

    return ProjectMemberResponse(
        user_id=member.user_id,
        username=member.username,
        user_email=member.user_email or "",
        role=member.role.value,
    )


async def get_project_detail(
    db: AsyncSession, project_id: str, current_user: dict[str, Any]
) -> ProjectDetailResponse:
    user_id = UUID(str(current_user["sub"]))
    project = await get_project_by_id(db, project_id)
    if not project:
        raise ProjectNotFound(project_id=project_id)

    membership = await get_membership(db, project_id, user_id)
    if not membership:
        raise ProjectAccessDenied(project_id=project_id)

    return ProjectDetailResponse.model_validate(project, from_attributes=True)
