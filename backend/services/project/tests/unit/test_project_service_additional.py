from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

import aiokafka
import pytest
from app.exceptions.project import (
    ProjectAccessDenied,
    ProjectMemberAlreadyExists,
    ProjectNotFound,
)
from app.models.project import AddMemberRequest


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


def test_generate_project_id_with_empty_title_uses_prj_prefix():
    # Arrange / Act (coverage gap: fallback prefix branch)
    value = project_service._generate_project_id("   ", 12)

    # Assert
    assert value == "PRJ-12"


@pytest.mark.asyncio
async def test_list_user_projects_happy_path_maps_response(
    fake_db_session, fake_auth_context
):
    # Arrange (coverage gap: list mapping branch)
    rows = [
        SimpleNamespace(
            project_id="PRJ-1",
            title="Alpha",
            owner_username="owner",
            total_issues=2,
            created_at=datetime.now(UTC),
        )
    ]

    # Act
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(project_service, "get_user_projects", AsyncMock(return_value=rows))
        result = await project_service.list_user_projects(
            fake_db_session, fake_auth_context
        )

    # Assert
    assert len(result) == 1
    assert result[0].project_id == "PRJ-1"


@pytest.mark.asyncio
async def test_list_project_members_for_user_project_not_found(
    fake_db_session, fake_auth_context
):
    # Arrange / Act / Assert (coverage gap: not found branch)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(project_service, "get_project_by_id", AsyncMock(return_value=None))
        with pytest.raises(ProjectNotFound):
            await project_service.list_project_members_for_user(
                fake_db_session, "PRJ-404", fake_auth_context
            )


@pytest.mark.asyncio
async def test_list_project_members_for_user_access_denied(
    fake_db_session, fake_auth_context
):
    # Arrange / Act / Assert (coverage gap: membership authorization branch)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            project_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace()),
        )
        mp.setattr(project_service, "get_membership", AsyncMock(return_value=None))
        with pytest.raises(ProjectAccessDenied):
            await project_service.list_project_members_for_user(
                fake_db_session, "PRJ-1", fake_auth_context
            )


@pytest.mark.asyncio
async def test_get_project_detail_access_denied(fake_db_session, fake_auth_context):
    # Arrange / Act / Assert (coverage gap: detail authorization branch)
    project = SimpleNamespace(
        project_id="PRJ-1",
        title="Alpha",
        description="x",
        owner_id=UUID(fake_auth_context["sub"]),
        owner_username="owner",
        total_issues=0,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            project_service, "get_project_by_id", AsyncMock(return_value=project)
        )
        mp.setattr(project_service, "get_membership", AsyncMock(return_value=None))
        with pytest.raises(ProjectAccessDenied):
            await project_service.get_project_detail(
                fake_db_session, "PRJ-1", fake_auth_context
            )


@pytest.mark.asyncio
async def test_add_member_to_project_duplicate_member_raises(
    fake_db_session, fake_auth_context
):
    # Arrange (coverage gap: duplicate prevention branch)
    target_user_id = uuid4()
    body = AddMemberRequest(
        user_id=target_user_id,
        username="existing",
        user_email="existing@example.com",
    )
    caller_membership = SimpleNamespace(user_id=UUID(fake_auth_context["sub"]))
    existing_membership = SimpleNamespace(user_id=target_user_id)

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            project_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace(title="P")),
        )
        mp.setattr(
            project_service,
            "get_membership",
            AsyncMock(side_effect=[caller_membership, existing_membership]),
        )
        with pytest.raises(ProjectMemberAlreadyExists):
            await project_service.add_member_to_project(
                fake_db_session, "PRJ-1", fake_auth_context, body
            )
