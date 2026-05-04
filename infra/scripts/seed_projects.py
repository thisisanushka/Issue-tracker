"""
Seed the project service database (project_db) with projects, issues, and comments.

Run seed_users.py first so member UUIDs exist in user_db.

From this directory (after `uv sync`): `uv run python seed_projects.py`
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv
from faker import Faker

_SCRIPTS_DIR = Path(__file__).resolve().parent
_PROJECT_SVC = (
    _SCRIPTS_DIR / ".." / ".." / "backend" / "services" / "project"
).resolve()
_APP_DIR = _PROJECT_SVC / "app"
if not _APP_DIR.is_dir():
    raise RuntimeError(
        f"Expected project service at {_PROJECT_SVC!s} (missing app/). "
        "Run from project-3/infra/scripts or set PYTHONPATH to that service root."
    )
sys.path.insert(0, str(_PROJECT_SVC))
sys.path.insert(1, str(_SCRIPTS_DIR))

load_dotenv(_PROJECT_SVC / ".env")

import app.db.schemas  # noqa: E402, F401
from app.db.conn import AsyncSessionLocal, Base, engine  # noqa: E402
from app.db.schemas.comment import Comment  # noqa: E402
from app.db.schemas.issue import (  # noqa: E402
    Issue,
    IssueLabel,
    IssueType,
    Priority,
    Status,
)
from app.db.schemas.project import Project, ProjectMember, ProjectRole  # noqa: E402
from seed_data import (  # noqa: E402
    COMMENTS_PER_ISSUE,
    FAKER_SEED,
    ISSUE_TYPES_CYCLE,
    ISSUES_PER_PROJECT,
    PRIORITY_CYCLE,
    SEED_PROJECTS,
    SEED_TEAM,
    STATUS_CYCLE,
)
from sqlalchemy import delete, select, text  # noqa: E402


def _generate_project_id(title: str, row_id: int) -> str:
    """Matches `project_service._generate_project_id` (business key for API)."""
    clean_title = "".join(title.split())
    prefix = (clean_title[:3] or "PRJ").upper()
    return f"{prefix}-{row_id}"


async def ensure_project_schema() -> None:
    """Match project service startup: `create_all` + comment-table patches."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(
            text("ALTER TABLE comments ADD COLUMN IF NOT EXISTS project_id VARCHAR")
        )
        await conn.execute(
            text("ALTER TABLE comments ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP")
        )
        await conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS ix_comments_project_id "
                "ON comments (project_id)"
            )
        )
        await conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS ix_comments_deleted_at "
                "ON comments (deleted_at)"
            )
        )
        await conn.execute(
            text("ALTER TABLE comments ALTER COLUMN project_id SET NOT NULL")
        )


async def _delete_project_cascade(session, project: Project) -> None:
    if project.project_id is None:
        await session.execute(delete(Project).where(Project.id == project.id))
        await session.flush()
        return
    pid = project.project_id
    await session.execute(delete(Comment).where(Comment.project_id == pid))
    await session.execute(
        delete(IssueLabel).where(IssueLabel.issue_id.like(f"{pid}-%"))
    )
    await session.execute(delete(Issue).where(Issue.project_id == pid))
    await session.execute(delete(ProjectMember).where(ProjectMember.project_id == pid))
    await session.execute(delete(Project).where(Project.id == project.id))
    await session.flush()


async def _remove_existing_seed_projects(session) -> None:
    for spec in SEED_PROJECTS:
        result = await session.execute(
            select(Project).where(Project.title == spec["title"])
        )
        existing = result.scalar_one_or_none()
        if existing is not None:
            await _delete_project_cascade(session, existing)


def _issue_type(i: int) -> IssueType:
    return IssueType[ISSUE_TYPES_CYCLE[i % len(ISSUE_TYPES_CYCLE)]]


def _status(i: int) -> Status:
    return Status[STATUS_CYCLE[i % len(STATUS_CYCLE)]]


def _priority(i: int) -> Priority:
    return Priority[PRIORITY_CYCLE[i % len(PRIORITY_CYCLE)]]


async def seed() -> None:
    fake = Faker()
    fake.seed_instance(FAKER_SEED)

    team = list(SEED_TEAM)
    async with AsyncSessionLocal() as session:
        await _remove_existing_seed_projects(session)

        for p_index, spec in enumerate(SEED_PROJECTS):
            owner = team[p_index % len(team)]
            project = Project(
                project_id=None,
                title=spec["title"],
                description=spec["description"],
                owner_id=owner["id"],
                owner_username=owner["username"],
                total_issues=0,
            )
            session.add(project)
            await session.flush()

            project.project_id = _generate_project_id(project.title, project.id)
            pid = project.project_id

            members: list[ProjectMember] = []
            for member in team:
                role = (
                    ProjectRole.OWNER
                    if member["id"] == owner["id"]
                    else ProjectRole.DEVELOPER
                )
                members.append(
                    ProjectMember(
                        project_id=pid,
                        user_id=member["id"],
                        username=member["username"],
                        user_email=member["email"],
                        role=role,
                    )
                )
            session.add_all(members)

            issues: list[Issue] = []
            for n in range(1, ISSUES_PER_PROJECT + 1):
                idx = n - 1
                reporter = team[idx % len(team)]
                assignee = team[(idx + 3) % len(team)]
                issue_id = f"{pid}-{n}"
                title = (
                    f"{spec['title'][:40]} · {fake.sentence(nb_words=8).rstrip('.')}"
                )[:500]
                description = (
                    f"Context: {spec['title']}. {fake.paragraph(nb_sentences=4)}"
                )[:4000]
                issues.append(
                    Issue(
                        issue_id=issue_id,
                        project_id=pid,
                        parent_id=None,
                        title=title,
                        description=description,
                        issue_type=_issue_type(idx + p_index),
                        status=_status(idx + p_index),
                        priority=_priority(idx + p_index),
                        reporter_id=reporter["id"],
                        reporter_name=reporter["name"],
                        assignee_id=assignee["id"],
                        assignee_name=assignee["name"],
                        due_date=None,
                    )
                )
            session.add_all(issues)
            project.total_issues = ISSUES_PER_PROJECT

            comments: list[Comment] = []
            for n in range(1, ISSUES_PER_PROJECT + 1):
                issue_id = f"{pid}-{n}"
                for c in range(COMMENTS_PER_ISSUE):
                    author = team[(n + c + p_index) % len(team)]
                    body = fake.text(max_nb_chars=240)
                    comments.append(
                        Comment(
                            project_id=pid,
                            issue_id=issue_id,
                            author_id=author["id"],
                            author_name=author["name"],
                            body=body,
                            deleted_at=None,
                        )
                    )
            session.add_all(comments)

        await session.commit()

    total_issues = len(SEED_PROJECTS) * ISSUES_PER_PROJECT
    total_comments = total_issues * COMMENTS_PER_ISSUE
    print(
        f"Seeded {len(SEED_PROJECTS)} projects, "
        f"{total_issues} issues ({ISSUES_PER_PROJECT} each), "
        f"{total_comments} comments ({COMMENTS_PER_ISSUE} per issue)."
    )


async def main() -> None:
    try:
        await ensure_project_schema()
        await seed()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
