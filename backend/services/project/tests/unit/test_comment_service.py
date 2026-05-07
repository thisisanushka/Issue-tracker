from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import aiokafka
import pytest
from app.exceptions.comment import CommentAlreadyDeleted, CommentUnauthorized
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


@pytest.mark.asyncio
async def test_create_new_comment_mentions_skip_author_and_publish_others(
    fake_db_session, fake_auth_context
):
    # Arrange (purpose: mention event fanout and self-skip behavior)
    author_id = uuid4()
    other_id = uuid4()
    issue = SimpleNamespace(issue_id="PRJ-1-1", title="Issue title")
    project = SimpleNamespace(project_id="PRJ-1", title="Project")
    comment_obj = SimpleNamespace(
        id=uuid4(),
        project_id="PRJ-1",
        issue_id="PRJ-1-1",
        author_id=author_id,
        author_name="author",
        body="hello @author @other",
        deleted_at=None,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    members = [
        SimpleNamespace(
            user_id=author_id, username="author", user_email="author@example.com"
        ),
        SimpleNamespace(
            user_id=other_id, username="other", user_email="other@example.com"
        ),
    ]
    publish = AsyncMock()

    # Act
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            comment_service, "get_project_by_id", AsyncMock(return_value=project)
        )
        mp.setattr(comment_service, "get_issue_by_id", AsyncMock(return_value=issue))
        mp.setattr(
            comment_service, "create_comment", AsyncMock(return_value=comment_obj)
        )
        mp.setattr(
            comment_service,
            "extract_mention_handles",
            lambda _text: ["author", "other"],
        )
        mp.setattr(
            comment_service,
            "get_project_members_by_usernames",
            AsyncMock(return_value=members),
        )
        mp.setattr(comment_service, "publish_notification", publish)
        result = await comment_service.create_new_comment(
            fake_db_session,
            "PRJ-1",
            "PRJ-1-1",
            author_id,
            "author",
            CreateCommentRequest(body="hello @author @other"),
            fake_auth_context,
        )

    # Assert
    assert str(result.author_id) == str(author_id)
    publish.assert_awaited_once()
    fake_db_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_existing_comment_unauthorized_raises(fake_db_session):
    # Arrange (purpose: authorization failure branch)
    author_id = uuid4()
    comment = SimpleNamespace(
        id=uuid4(),
        project_id="PRJ-1",
        issue_id="PRJ-1-1",
        author_id=uuid4(),  # not caller
        deleted_at=None,
    )

    # Act / Assert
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
            await comment_service.update_existing_comment(
                fake_db_session,
                "PRJ-1",
                "PRJ-1-1",
                comment.id,
                author_id,
                UpdateCommentRequest(body="edited"),
            )


@pytest.mark.asyncio
async def test_delete_existing_comment_already_deleted_raises(fake_db_session):
    # Arrange (purpose: business rule failure for deleted comments)
    author_id = uuid4()
    comment = SimpleNamespace(
        id=uuid4(),
        project_id="PRJ-1",
        issue_id="PRJ-1-1",
        author_id=author_id,
        deleted_at=datetime.now(UTC),
    )

    # Act / Assert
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
        with pytest.raises(CommentAlreadyDeleted):
            await comment_service.delete_existing_comment(
                fake_db_session, "PRJ-1", "PRJ-1-1", comment.id, author_id
            )


@pytest.mark.asyncio
async def test_search_mentions_blank_query_returns_empty_without_repo_call(
    fake_db_session,
):
    # Arrange (purpose: edge case; avoid unnecessary dependency call)
    search_repo = AsyncMock()

    # Act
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
        result = await comment_service.search_mentions(
            fake_db_session, "PRJ-1", "PRJ-1-1", "   "
        )

    # Assert
    assert result == []
    search_repo.assert_not_awaited()
