from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import aiokafka
import pytest
from app.db.schemas.issue import IssueType, Priority, Status
from app.exceptions.issue import IssueEmptyUpdate, IssueParentNotFound
from app.models.issue import CreateIssueRequest, UpdateIssueRequest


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


from app.service import issue_service  # noqa: E402


@pytest.mark.asyncio
async def test_create_new_issue_parent_not_found_raises(
    fake_db_session, fake_auth_context
):
    # Arrange (purpose: business rule failure when parent issue missing)
    body = CreateIssueRequest(
        title="Task",
        description="desc",
        issue_type=IssueType.TASK,
        reporter_id=uuid4(),
        reporter_name="reporter",
        parent_id="PRJ-1-999",
    )
    project = SimpleNamespace(project_id="PRJ-1", total_issues=1, title="Project")

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issue_service, "get_project_by_id", AsyncMock(return_value=project))
        mp.setattr(issue_service, "get_issue_by_id", AsyncMock(return_value=None))
        with pytest.raises(IssueParentNotFound):
            await issue_service.create_new_issue(
                fake_db_session, "PRJ-1", body, fake_auth_context
            )


@pytest.mark.asyncio
async def test_create_new_issue_assignee_publishes_assignment_notification(
    fake_db_session, fake_auth_context
):
    # Arrange (purpose: assignee path dispatches assignment notification)
    assignee_id = uuid4()
    reporter_id = uuid4()
    body = CreateIssueRequest(
        title="Task",
        description="desc",
        issue_type=IssueType.TASK,
        reporter_id=reporter_id,
        reporter_name="reporter",
        assignee_id=assignee_id,
        assignee_name="assignee",
    )
    project = SimpleNamespace(project_id="PRJ-1", total_issues=0, title="Project")
    issue_obj = SimpleNamespace(
        issue_id="PRJ-1-1",
        project_id="PRJ-1",
        title="Task",
        description="desc",
        issue_type=IssueType.TASK,
        status=Status.TODO,
        priority=Priority.LOW,
        reporter_id=reporter_id,
        reporter_name="reporter",
        assignee_id=assignee_id,
        assignee_name="assignee",
        parent_id=None,
        due_date=datetime.now(UTC),
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    publish = AsyncMock()

    # Act
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issue_service, "get_project_by_id", AsyncMock(return_value=project))
        mp.setattr(issue_service, "create_issue", AsyncMock(return_value=issue_obj))
        mp.setattr(issue_service, "increment_project_total_issues", AsyncMock())
        mp.setattr(
            issue_service,
            "messaging_factory",
            lambda event, body: {"event": event, "payload": body},
        )
        mp.setattr(issue_service.kafka_producer, "send", AsyncMock())
        mp.setattr(
            issue_service,
            "_recipient_payload",
            AsyncMock(
                return_value={
                    "user_id": str(assignee_id),
                    "username": "assignee",
                    "email": "a@example.com",
                }
            ),
        )
        mp.setattr(issue_service, "publish_notification", publish)
        result = await issue_service.create_new_issue(
            fake_db_session, "PRJ-1", body, fake_auth_context
        )

    # Assert
    assert result.issue_id == "PRJ-1-1"
    publish.assert_awaited_once()
    fake_db_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_issue_fields_empty_update_raises(
    fake_db_session, fake_auth_context
):
    # Arrange (purpose: validation failure on PATCH with no fields)
    existing = SimpleNamespace(
        issue_id="PRJ-1-1",
        assignee_id=None,
        assignee_name=None,
        status=Status.TODO,
        priority=Priority.LOW,
    )

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issue_service, "get_issue_by_id", AsyncMock(return_value=existing))
        with pytest.raises(IssueEmptyUpdate):
            await issue_service.update_issue_fields(
                fake_db_session,
                "PRJ-1",
                "PRJ-1-1",
                UpdateIssueRequest(),
                fake_auth_context,
            )


@pytest.mark.asyncio
async def test_update_issue_fields_assignee_change_publishes_event(
    fake_db_session, fake_auth_context
):
    # Arrange (purpose: assignment transition event behavior)
    old_assignee = uuid4()
    new_assignee = uuid4()
    existing = SimpleNamespace(
        issue_id="PRJ-1-1",
        project_id="PRJ-1",
        title="Task",
        description="desc",
        issue_type=IssueType.TASK,
        assignee_id=old_assignee,
        assignee_name="old_assignee",
        reporter_id=uuid4(),
        reporter_name="reporter",
        parent_id=None,
        due_date=datetime.now(UTC),
        status=Status.TODO,
        priority=Priority.LOW,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    updated = SimpleNamespace(
        **{
            **existing.__dict__,
            "assignee_id": new_assignee,
            "assignee_name": "new_assignee",
        }
    )
    publish = AsyncMock()

    # Act
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issue_service, "get_issue_by_id", AsyncMock(side_effect=[existing]))
        mp.setattr(issue_service, "update_issue", AsyncMock(return_value=updated))
        mp.setattr(
            issue_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace(title="Project")),
        )
        mp.setattr(
            issue_service,
            "_recipient_payload",
            AsyncMock(
                return_value={
                    "user_id": str(new_assignee),
                    "username": "new_assignee",
                    "email": "n@example.com",
                }
            ),
        )
        mp.setattr(issue_service, "publish_notification", publish)
        result = await issue_service.update_issue_fields(
            fake_db_session,
            "PRJ-1",
            "PRJ-1-1",
            UpdateIssueRequest(assignee_id=new_assignee, assignee_name="new_assignee"),
            fake_auth_context,
        )

    # Assert
    assert result.assignee_name == "new_assignee"
    publish.assert_awaited_once()
    fake_db_session.commit.assert_awaited_once()
