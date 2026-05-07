from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

import aiokafka
import pytest
from app.db.schemas.project import ProjectRole
from app.exceptions.project import ProjectAccessDenied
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


from app.service import project_service  # noqa: E402


@pytest.mark.asyncio
async def test_create_project_service_happy_path_dispatches_search_event(
    fake_db_session, fake_auth_context
):
    # Arrange (purpose: happy-path project creation + kafka dispatch)
    payload = ProjectCreateRequest(title="Test Project", description="desc")

    async def create_project_in_db_side_effect(_db, project):
        project.id = 7
        project.created_at = datetime.now(UTC)
        project.updated_at = datetime.now(UTC)
        return project

    create_project_mock = AsyncMock(side_effect=create_project_in_db_side_effect)
    add_member_mock = AsyncMock()
    kafka_send = AsyncMock()

    # Act
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(project_service, "create_project_in_db", create_project_mock)
        mp.setattr(project_service, "add_member", add_member_mock)
        mp.setattr(
            project_service,
            "messaging_factory",
            lambda event, body: {"event": event, "payload": body},
        )
        mp.setattr(project_service.kafka_producer, "send", kafka_send)
        result = await project_service.create_project_service(
            fake_db_session, fake_auth_context, payload
        )

    # Assert
    assert result.project_id == "TES-7"
    assert result.title == "Test Project"
    fake_db_session.commit.assert_awaited_once()
    add_member_mock.assert_awaited_once()
    kafka_send.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_project_service_kafka_failure_does_not_fail_request(
    fake_db_session, fake_auth_context
):
    # Arrange (purpose: external dependency failure fallback; mocked: kafka send)
    payload = ProjectCreateRequest(title="Fallback", description="desc")

    async def create_project_in_db_side_effect(_db, project):
        project.id = 9
        project.created_at = datetime.now(UTC)
        project.updated_at = datetime.now(UTC)
        return project

    # Act
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            project_service,
            "create_project_in_db",
            AsyncMock(side_effect=create_project_in_db_side_effect),
        )
        mp.setattr(project_service, "add_member", AsyncMock())
        mp.setattr(
            project_service,
            "messaging_factory",
            lambda event, body: {"event": event, "payload": body},
        )
        mp.setattr(
            project_service.kafka_producer,
            "send",
            AsyncMock(side_effect=RuntimeError("kafka unavailable")),
        )
        result = await project_service.create_project_service(
            fake_db_session, fake_auth_context, payload
        )

    # Assert
    assert result.project_id == "FAL-9"
    fake_db_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_add_member_to_project_authorization_failure_raises_access_denied(
    fake_db_session, fake_auth_context
):
    # Arrange (purpose: authorization failure; mocked: project/membership lookups)
    body = AddMemberRequest(
        user_id=uuid4(),
        username="new_member",
        user_email="new_member@example.com",
    )

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            project_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace(title="P")),
        )
        mp.setattr(project_service, "get_membership", AsyncMock(side_effect=[None]))
        with pytest.raises(ProjectAccessDenied):
            await project_service.add_member_to_project(
                fake_db_session, "PRJ-1", fake_auth_context, body
            )


@pytest.mark.asyncio
async def test_add_member_to_project_happy_path_publishes_notification(
    fake_db_session, fake_auth_context
):
    # Arrange (purpose: event dispatch behavior on successful member add)
    target_user_id = uuid4()
    body = AddMemberRequest(
        user_id=target_user_id,
        username="new_member",
        user_email="new_member@example.com",
    )
    caller_membership = SimpleNamespace(user_id=UUID(fake_auth_context["sub"]))
    member_refresh = AsyncMock()
    publish = AsyncMock()

    async def refresh_side_effect(obj):
        if hasattr(obj, "role"):
            obj.role = ProjectRole.DEVELOPER

    fake_db_session.refresh = AsyncMock(side_effect=refresh_side_effect)

    # Act
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            project_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace(title="P")),
        )
        mp.setattr(
            project_service,
            "get_membership",
            AsyncMock(side_effect=[caller_membership, None]),
        )
        mp.setattr(project_service, "add_member", member_refresh)
        mp.setattr(project_service, "publish_notification", publish)
        result = await project_service.add_member_to_project(
            fake_db_session, "PRJ-1", fake_auth_context, body
        )

    # Assert
    assert str(result.user_id) == str(target_user_id)
    assert result.role == ProjectRole.DEVELOPER.value
    publish.assert_awaited_once()
    fake_db_session.commit.assert_awaited_once()
