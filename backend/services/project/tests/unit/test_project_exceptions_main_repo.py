from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock

import aiokafka
import pytest
from app.exceptions.project import (
    ProjectAccessDenied,
    ProjectMemberAlreadyExists,
    ProjectNotFound,
)
from app.repo import comment_repo, issue_repo, project_repo
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError


class _DummyAIOKafkaProducer:
    def __init__(self, *args, **kwargs):
        pass

    async def start(self):
        return None

    async def stop(self):
        return None

    async def send_and_wait(self, *args, **kwargs):
        return None


aiokafka.AIOKafkaProducer = _DummyAIOKafkaProducer


from app import main as project_main  # noqa: E402
from app.exceptions import handlers as project_handlers  # noqa: E402
from app.exceptions.base import AppException  # noqa: E402


def test_project_exception_classes_values():
    # Arrange / Act
    e1 = ProjectNotFound("P")
    e2 = ProjectAccessDenied("P")
    e3 = ProjectMemberAlreadyExists("P", "u")

    # Assert
    assert (e1.status_code, e2.status_code, e3.status_code) == (404, 404, 409)
    assert "project" in e1.message.lower()


@pytest.mark.asyncio
async def test_project_exception_handlers_map_errors():
    # Arrange
    app = FastAPI()
    project_handlers.register_exception_handlers(app)
    app_handler = app.exception_handlers[AppException]
    http_handler = app.exception_handlers[HTTPException]
    reqval_handler = app.exception_handlers[RequestValidationError]
    catchall_handler = app.exception_handlers[Exception]

    # Act
    r1 = await app_handler(SimpleNamespace(), AppException("x", 409))
    r2 = await http_handler(
        SimpleNamespace(), HTTPException(status_code=403, detail="forbidden")
    )
    r3 = await reqval_handler(SimpleNamespace(), RequestValidationError([]))
    r4 = await catchall_handler(SimpleNamespace(), RuntimeError("boom"))

    # Assert
    assert (r1.status_code, r2.status_code, r3.status_code, r4.status_code) == (
        409,
        403,
        422,
        500,
    )


@pytest.mark.asyncio
async def test_project_main_apply_schema_patches_executes_all_sql():
    # Arrange
    conn = SimpleNamespace(run_sync=AsyncMock(), execute=AsyncMock())

    # Act
    await project_main._apply_schema_patches(conn)

    # Assert
    assert conn.run_sync.await_count == 1
    assert conn.execute.await_count == 5


@pytest.mark.asyncio
async def test_project_main_lifespan_starts_and_stops_kafka():
    # Arrange
    @asynccontextmanager
    async def fake_begin():
        yield SimpleNamespace()

    with pytest.MonkeyPatch.context() as mp:
        fake_engine = SimpleNamespace(begin=fake_begin)
        mp.setattr(project_main, "engine", fake_engine)
        mp.setattr(project_main, "_apply_schema_patches", AsyncMock())
        start = AsyncMock()
        stop = AsyncMock()
        mp.setattr(project_main.kafka_producer, "start", start)
        mp.setattr(project_main.kafka_producer, "stop", stop)

        # Act
        async with project_main.lifespan(project_main.app):
            pass

    # Assert
    start.assert_awaited_once()
    stop.assert_awaited_once()


def test_project_main_health_check_payload():
    # Arrange / Act
    payload = project_main.health_check()

    # Assert
    assert payload["status"] == "ok"


@pytest.mark.asyncio
async def test_project_repo_functions_shapes(fake_db_session):
    # Arrange
    one = SimpleNamespace(scalar_one_or_none=lambda: "row")
    many = SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: ["a", "b"]))
    fake_db_session.execute = AsyncMock(side_effect=[one, many, one, many])

    # Act
    p = await project_repo.get_project_by_id(fake_db_session, "P")
    plist = await project_repo.get_user_projects(fake_db_session, "uid")
    m = await project_repo.get_membership(fake_db_session, "P", "uid")
    ml = await project_repo.list_project_members(fake_db_session, "P")

    # Assert
    assert p == "row"
    assert plist == ["a", "b"]
    assert m == "row"
    assert ml == ["a", "b"]


@pytest.mark.asyncio
async def test_project_repo_get_member_email_trims_and_handles_missing():
    # Arrange / Act
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(project_repo, "get_membership", AsyncMock(return_value=None))
        none_val = await project_repo.get_member_email(AsyncMock(), "P", "u")
        mp.setattr(
            project_repo,
            "get_membership",
            AsyncMock(return_value=SimpleNamespace(user_email="  e@example.com  ")),
        )
        email = await project_repo.get_member_email(AsyncMock(), "P", "u")

    # Assert
    assert none_val is None
    assert email == "e@example.com"


@pytest.mark.asyncio
async def test_issue_repo_branch_helpers(fake_db_session):
    # Arrange
    fake_db_session.execute = AsyncMock(
        side_effect=[
            SimpleNamespace(scalar_one_or_none=lambda: "project"),
            SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: ["i1"])),
            SimpleNamespace(scalar_one_or_none=lambda: "issue"),
            SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: ["c1"])),
            SimpleNamespace(fetchall=lambda: [("bug",), ("p1",)]),
            SimpleNamespace(fetchall=lambda: [("ISS-1", "bug")]),
        ]
    )

    # Act
    p = await issue_repo.get_project_by_id(fake_db_session, "P")
    i = await issue_repo.get_issues_by_project(fake_db_session, "P")
    one = await issue_repo.get_issue_by_id(fake_db_session, "P", "I")
    c = await issue_repo.get_comments_for_issue(fake_db_session, "I")
    labels = await issue_repo.get_labels_for_issue(fake_db_session, "I")
    labels_map = await issue_repo.get_labels_for_issues_batch(
        fake_db_session, ["ISS-1"]
    )
    empty_map = await issue_repo.get_labels_for_issues_batch(fake_db_session, [])

    # Assert
    assert (p, i, one, c) == ("project", ["i1"], "issue", ["c1"])
    assert labels == ["bug", "p1"]
    assert labels_map == {"ISS-1": ["bug"]}
    assert empty_map == {}


@pytest.mark.asyncio
async def test_issue_repo_create_update_increment(fake_db_session):
    # Arrange
    fake_db_session.flush = AsyncMock()
    fake_db_session.refresh = AsyncMock()
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issue_repo, "Issue", lambda **kwargs: SimpleNamespace(**kwargs))
        created = await issue_repo.create_issue(
            fake_db_session, issue_id="I", project_id="P", due_date=None
        )
        updated = await issue_repo.update_issue(
            fake_db_session, created, {"title": "new"}
        )
        await issue_repo.increment_project_total_issues(fake_db_session, "P")

    # Assert
    assert created.issue_id == "I"
    assert updated.title == "new"
    assert fake_db_session.flush.await_count >= 2
    fake_db_session.execute.assert_awaited()


@pytest.mark.asyncio
async def test_comment_repo_core_paths(fake_db_session):
    # Arrange
    fake_db_session.flush = AsyncMock()
    fake_db_session.refresh = AsyncMock()
    fake_db_session.execute = AsyncMock(
        side_effect=[
            SimpleNamespace(scalar_one_or_none=lambda: "project"),
            SimpleNamespace(scalar_one_or_none=lambda: "issue"),
            SimpleNamespace(scalar_one_or_none=lambda: "comment"),
            SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: ["m1"])),
            SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: ["m2"])),
        ]
    )
    comment = SimpleNamespace(project_id="P", issue_id="I", body="b", deleted_at=None)
    created = await comment_repo.create_comment(
        fake_db_session, "P", "I", "u", "name", "body"
    )
    _ = await comment_repo.get_project_by_id(fake_db_session, "P")
    _ = await comment_repo.get_issue_by_id(fake_db_session, "P", "I")
    _ = await comment_repo.get_comment_by_id(fake_db_session, "cid")
    updated = await comment_repo.update_comment(fake_db_session, comment, "new")
    updated_body = updated.body
    deleted = await comment_repo.soft_delete_comment(
        fake_db_session, comment, "deleted"
    )
    mentions = await comment_repo.search_users_for_mentions(fake_db_session, "P", "al")
    users = await comment_repo.get_project_members_by_usernames(
        fake_db_session, "P", ["Alice"]
    )
    users_empty = await comment_repo.get_project_members_by_usernames(
        fake_db_session, "P", []
    )

    # Assert
    assert created.body == "body"
    assert updated_body == "new"
    assert deleted.body == "deleted"
    assert mentions == ["m1"]
    assert users == ["m2"]
    assert users_empty == []
