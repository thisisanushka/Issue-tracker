"""Repository layer for project SQLAlchemy operations."""

from uuid import UUID

from app.db.schemas.project import Project, ProjectMember
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def get_project_by_id(db: AsyncSession, project_id: str) -> Project | None:
    result = await db.execute(select(Project).where(Project.project_id == project_id))
    return result.scalar_one_or_none()


async def get_user_projects(db: AsyncSession, user_id: UUID) -> list[Project]:
    result = await db.execute(
        select(Project)
        .join(ProjectMember, ProjectMember.project_id == Project.project_id)
        .where(ProjectMember.user_id == user_id)
    )
    return list(result.scalars().all())


async def get_membership(
    db: AsyncSession, project_id: str, user_id: UUID
) -> ProjectMember | None:
    result = await db.execute(
        select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
    )
    return result.scalar_one_or_none()


async def create_project_in_db(db: AsyncSession, project: Project) -> Project:
    db.add(project)
    return project


async def add_member(db: AsyncSession, member: ProjectMember) -> ProjectMember:
    db.add(member)
    return member


async def list_project_members(
    db: AsyncSession, project_id: str
) -> list[ProjectMember]:
    result = await db.execute(
        select(ProjectMember)
        .where(ProjectMember.project_id == project_id)
        .order_by(ProjectMember.username)
    )
    return list(result.scalars().all())
