from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import aiokafka
import pytest
from app.models.comment import (
    CreateCommentRequest,
    DeleteCommentRequest,
    UpdateCommentRequest,
)
from app.models.issue import CreateIssueRequest, UpdateIssueRequest
from app.models.project import AddMemberRequest, ProjectCreateRequest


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


from app.api.v1 import analytics as analytics_api  # noqa: E402
from app.api.v1 import comments as comments_api  # noqa: E402
from app.api.v1 import issues as issues_api  # noqa: E402
from app.api.v1 import project as project_api  # noqa: E402


@pytest.mark.asyncio
async def test_project_api_create_and_list_and_get_routes_delegate():
    # Arrange
    create_mock = AsyncMock(return_value={"project_id": "PRJ-1"})
    list_mock = AsyncMock(return_value=[{"project_id": "PRJ-1"}])
    get_mock = AsyncMock(return_value={"project_id": "PRJ-1"})
    current_user = {"sub": str(uuid4()), "username": "u", "email": "u@example.com"}
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(project_api, "create_project_service", create_mock)
        mp.setattr(project_api, "list_user_projects", list_mock)
        mp.setattr(project_api, "get_project_detail", get_mock)

        # Act
        created_project = await project_api.create_project(
            ProjectCreateRequest(title="P", description="D"), current_user, AsyncMock()
        )
        listed_projects = await project_api.list_projects(current_user, AsyncMock())
        fetched_project = await project_api.get_project(
            "PRJ-1", current_user, AsyncMock()
        )

    # Assert
    assert created_project["project_id"] == "PRJ-1"
    assert listed_projects[0]["project_id"] == "PRJ-1"
    assert fetched_project["project_id"] == "PRJ-1"


@pytest.mark.asyncio
async def test_project_api_members_routes_delegate():
    # Arrange
    list_members = AsyncMock(return_value=[{"username": "a"}])
    add_member = AsyncMock(return_value={"username": "b"})
    current_user = {"sub": str(uuid4()), "username": "u", "email": "u@example.com"}
    body = AddMemberRequest(user_id=uuid4(), username="b", user_email="b@example.com")
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(project_api, "list_project_members_for_user", list_members)
        mp.setattr(project_api, "add_member_to_project", add_member)

        # Act
        m1 = await project_api.list_members("PRJ-1", current_user, AsyncMock())
        m2 = await project_api.add_member_endpoint(
            "PRJ-1", body, current_user, AsyncMock()
        )

    # Assert
    assert m1[0]["username"] == "a"
    assert m2["username"] == "b"


@pytest.mark.asyncio
async def test_issues_api_routes_delegate_to_service():
    # Arrange
    current_user = {"sub": str(uuid4()), "username": "u", "email": "u@example.com"}
    issue = SimpleNamespace(
        issue_id="PRJ-1-1",
        project_id="PRJ-1",
        title="x",
        description="d",
        issue_type="TASK",
        status="TODO",
        priority="LOW",
        reporter_id=None,
        reporter_name=None,
        assignee_id=None,
        assignee_name=None,
        parent_id=None,
        due_date=datetime.now(UTC),
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        labels=[],
        comments=[],
    )
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issues_api, "get_all_issues", AsyncMock(return_value=[issue]))
        mp.setattr(issues_api, "create_new_issue", AsyncMock(return_value=issue))
        mp.setattr(issues_api, "get_issue_detail", AsyncMock(return_value=issue))
        mp.setattr(issues_api, "update_issue_fields", AsyncMock(return_value=issue))

        # Act
        out1 = await issues_api.list_issues("PRJ-1", AsyncMock())
        out2 = await issues_api.create_issue_endpoint(
            "PRJ-1",
            CreateIssueRequest(
                title="t",
                description="d",
                reporter_id=uuid4(),
                reporter_name="r",
            ),
            current_user,
            AsyncMock(),
        )
        out3 = await issues_api.get_issue_endpoint("PRJ-1", "PRJ-1-1", AsyncMock())
        out4 = await issues_api.patch_issue_endpoint(
            "PRJ-1",
            "PRJ-1-1",
            UpdateIssueRequest(description="x"),
            current_user,
            AsyncMock(),
        )

    # Assert
    assert out1[0].issue_id == "PRJ-1-1"
    assert out2.issue_id == "PRJ-1-1"
    assert out3.issue_id == "PRJ-1-1"
    assert out4.issue_id == "PRJ-1-1"


@pytest.mark.asyncio
async def test_comments_api_routes_delegate_to_service():
    # Arrange
    current_user = {"sub": str(uuid4()), "username": "u", "email": "u@example.com"}
    comment = SimpleNamespace(
        id=uuid4(),
        project_id="PRJ-1",
        issue_id="PRJ-1-1",
        author_id=uuid4(),
        author_name="u",
        body="hello",
        deleted_at=None,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(comments_api, "create_new_comment", AsyncMock(return_value=comment))
        mp.setattr(
            comments_api, "update_existing_comment", AsyncMock(return_value=comment)
        )
        mp.setattr(
            comments_api, "delete_existing_comment", AsyncMock(return_value=comment)
        )
        mp.setattr(
            comments_api,
            "search_mentions",
            AsyncMock(
                return_value=[SimpleNamespace(username="alice", user_id=uuid4())]
            ),
        )

        # Act
        c1 = await comments_api.create_comment_endpoint(
            "PRJ-1",
            "PRJ-1-1",
            CreateCommentRequest(body="hello"),
            current_user,
            AsyncMock(),
        )
        c2 = await comments_api.update_comment_endpoint(
            "PRJ-1",
            "PRJ-1-1",
            comment.id,
            UpdateCommentRequest(body="x"),
            current_user,
            AsyncMock(),
        )
        c3 = await comments_api.delete_comment_endpoint(
            "PRJ-1",
            "PRJ-1-1",
            DeleteCommentRequest(comment_id=comment.id),
            current_user,
            AsyncMock(),
        )
        c4 = await comments_api.search_mention_users_endpoint(
            "PRJ-1", "PRJ-1-1", "ali", AsyncMock()
        )

    # Assert
    assert c1.body == "hello"
    assert c2.body == "hello"
    assert c3.body == "hello"
    assert c4[0].username == "alice"


@pytest.mark.asyncio
async def test_analytics_api_route_delegates_to_service():
    # Arrange
    payload = {
        "total_issues": 1,
        "by_status": [],
        "by_priority": [],
        "by_type": [],
        "combined": [],
    }
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(analytics_api, "get_analytics", AsyncMock(return_value=payload))

        # Act
        result = await analytics_api.get_project_analytics(
            "PRJ-1",
            SimpleNamespace(model_dump=lambda: {}),
            {"sub": "1"},
            AsyncMock(),
        )

    # Assert
    assert result["total_issues"] == 1
