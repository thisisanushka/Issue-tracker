from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import aiokafka
import pytest
from app.exceptions.comment import (
    CommentNotFound,
    CommentUnauthorized,
    IssueNotFound,
    ProjectNotFound,
)
from app.models.comment import CreateCommentRequest, UpdateCommentRequest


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


from app.service import comment_service  # noqa: E402


def _comment_obj(**overrides):
    base = {
        "id": uuid4(),
        "project_id": "PRJ-1",
        "issue_id": "PRJ-1-1",
        "author_id": uuid4(),
        "author_name": "author",
        "body": "body",
        "deleted_at": None,
        "created_at": datetime.now(UTC),
        "updated_at": datetime.now(UTC),
    }
    base.update(overrides)
    return SimpleNamespace(**base)


@pytest.mark.asyncio
async def test_create_new_comment_project_not_found_raises(
    fake_db_session, fake_auth_context
):
    # Arrange / Act / Assert (coverage gap: project guard branch)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(comment_service, "get_project_by_id", AsyncMock(return_value=None))
        with pytest.raises(ProjectNotFound):
            await comment_service.create_new_comment(
                fake_db_session,
                "PRJ-404",
                "PRJ-1-1",
                uuid4(),
                "author",
                CreateCommentRequest(body="hi"),
                fake_auth_context,
            )


@pytest.mark.asyncio
async def test_create_new_comment_issue_not_found_raises(
    fake_db_session, fake_auth_context
):
    # Arrange / Act / Assert (coverage gap: issue guard branch)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            comment_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace(title="P")),
        )
        mp.setattr(comment_service, "get_issue_by_id", AsyncMock(return_value=None))
        with pytest.raises(IssueNotFound):
            await comment_service.create_new_comment(
                fake_db_session,
                "PRJ-1",
                "PRJ-1-404",
                uuid4(),
                "author",
                CreateCommentRequest(body="hi"),
                fake_auth_context,
            )


@pytest.mark.asyncio
async def test_create_new_comment_long_body_truncates_snippet(
    fake_db_session, fake_auth_context
):
    # Arrange (coverage gap: snippet truncation branch > 200 chars)
    author_id = uuid4()
    comment = _comment_obj(author_id=author_id)
    long_body = "x" * 201
    publish = AsyncMock()
    member = SimpleNamespace(
        user_id=uuid4(), username="other", user_email="other@example.com"
    )

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            comment_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace(title="P")),
        )
        mp.setattr(
            comment_service,
            "get_issue_by_id",
            AsyncMock(return_value=SimpleNamespace(issue_id="PRJ-1-1", title="I")),
        )
        mp.setattr(comment_service, "create_comment", AsyncMock(return_value=comment))
        mp.setattr(comment_service, "extract_mention_handles", lambda _text: ["other"])
        mp.setattr(
            comment_service,
            "get_project_members_by_usernames",
            AsyncMock(return_value=[member]),
        )
        mp.setattr(comment_service, "publish_notification", publish)

        # Act
        await comment_service.create_new_comment(
            fake_db_session,
            "PRJ-1",
            "PRJ-1-1",
            author_id,
            "author",
            CreateCommentRequest(body=long_body),
            fake_auth_context,
        )

    # Assert
    payload = publish.await_args.args[1]
    assert payload["comment"]["body_snippet"].endswith("...")


@pytest.mark.asyncio
async def test_update_existing_comment_comment_not_found_for_mismatch(fake_db_session):
    # Arrange / Act / Assert (coverage gap: project/issue mismatch branch)
    comment = _comment_obj(project_id="PRJ-2")
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            comment_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace()),
        )
        mp.setattr(
            comment_service,
            "get_issue_by_id",
            AsyncMock(return_value=SimpleNamespace()),
        )
        mp.setattr(
            comment_service, "get_comment_by_id", AsyncMock(return_value=comment)
        )
        with pytest.raises(CommentNotFound):
            await comment_service.update_existing_comment(
                fake_db_session,
                "PRJ-1",
                "PRJ-1-1",
                comment.id,
                comment.author_id,
                UpdateCommentRequest(body="edited"),
            )


@pytest.mark.asyncio
async def test_delete_existing_comment_unauthorized_raises(fake_db_session):
    # Arrange / Act / Assert (coverage gap: delete authorization branch)
    comment = _comment_obj(author_id=uuid4())
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            comment_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace()),
        )
        mp.setattr(
            comment_service,
            "get_issue_by_id",
            AsyncMock(return_value=SimpleNamespace()),
        )
        mp.setattr(
            comment_service, "get_comment_by_id", AsyncMock(return_value=comment)
        )
        with pytest.raises(CommentUnauthorized):
            await comment_service.delete_existing_comment(
                fake_db_session,
                "PRJ-1",
                "PRJ-1-1",
                comment.id,
                uuid4(),
            )


@pytest.mark.asyncio
async def test_search_mentions_issue_not_found_raises(fake_db_session):
    # Arrange / Act / Assert (coverage gap: search issue guard branch)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            comment_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace()),
        )
        mp.setattr(comment_service, "get_issue_by_id", AsyncMock(return_value=None))
        with pytest.raises(IssueNotFound):
            await comment_service.search_mentions(
                fake_db_session, "PRJ-1", "PRJ-1-404", "ali"
            )


@pytest.mark.asyncio
async def test_search_mentions_normalizes_query_and_passes_limit(fake_db_session):
    # Arrange (coverage gap: normalized query + repo invocation branch)
    member = SimpleNamespace(username="alice", user_id=uuid4())
    search_repo = AsyncMock(return_value=[member])
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            comment_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace()),
        )
        mp.setattr(
            comment_service,
            "get_issue_by_id",
            AsyncMock(return_value=SimpleNamespace()),
        )
        mp.setattr(comment_service, "search_users_for_mentions", search_repo)

        # Act
        result = await comment_service.search_mentions(
            fake_db_session, "PRJ-1", "PRJ-1-1", "  ALI "
        )

    # Assert
    assert len(result) == 1
    assert result[0].username == "alice"
    search_repo.assert_awaited_once_with(fake_db_session, "PRJ-1", "ali", limit=10)
