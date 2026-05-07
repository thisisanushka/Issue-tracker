from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import aiokafka
import pytest
from app.db.schemas.issue import IssueType, Priority, Status
from app.exceptions.issue import (
    IssueNotFound,
    IssueParentNotFound,
    IssueProjectNotFound,
    IssueSelfReference,
)
from app.models.issue import UpdateIssueRequest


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


def _issue_obj(**overrides):
    base = {
        "issue_id": "PRJ-1-1",
        "project_id": "PRJ-1",
        "title": "Task",
        "description": "desc",
        "issue_type": IssueType.TASK,
        "status": Status.TODO,
        "priority": Priority.LOW,
        "reporter_id": uuid4(),
        "reporter_name": "reporter",
        "assignee_id": None,
        "assignee_name": None,
        "parent_id": None,
        "due_date": datetime.now(UTC),
        "created_at": datetime.now(UTC),
        "updated_at": datetime.now(UTC),
    }
    base.update(overrides)
    return SimpleNamespace(**base)


@pytest.mark.asyncio
async def test_get_all_issues_project_not_found_raises(fake_db_session):
    # Arrange / Act / Assert (coverage gap: project existence guard)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issue_service, "get_project_by_id", AsyncMock(return_value=None))
        with pytest.raises(IssueProjectNotFound):
            await issue_service.get_all_issues(fake_db_session, "PRJ-404")


@pytest.mark.asyncio
async def test_get_all_issues_applies_labels_map(fake_db_session):
    # Arrange (coverage gap: label enrichment branch)
    issue = _issue_obj()
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            issue_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace()),
        )
        mp.setattr(
            issue_service, "get_issues_by_project", AsyncMock(return_value=[issue])
        )
        mp.setattr(
            issue_service,
            "get_labels_for_issues_batch",
            AsyncMock(return_value={"PRJ-1-1": ["bug", "p1"]}),
        )
        result = await issue_service.get_all_issues(fake_db_session, "PRJ-1")

    # Assert
    assert len(result) == 1
    assert result[0].labels == ["bug", "p1"]


@pytest.mark.asyncio
async def test_get_issue_detail_not_found_raises(fake_db_session):
    # Arrange / Act / Assert (coverage gap: issue missing branch)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issue_service, "get_issue_by_id", AsyncMock(return_value=None))
        with pytest.raises(IssueNotFound):
            await issue_service.get_issue_detail(fake_db_session, "PRJ-1", "PRJ-1-42")


@pytest.mark.asyncio
async def test_update_issue_fields_self_parent_raises(
    fake_db_session, fake_auth_context
):
    # Arrange (coverage gap: self-reference validation)
    issue = _issue_obj()
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issue_service, "get_issue_by_id", AsyncMock(return_value=issue))
        with pytest.raises(IssueSelfReference):
            await issue_service.update_issue_fields(
                fake_db_session,
                "PRJ-1",
                "PRJ-1-1",
                UpdateIssueRequest(parent_id="PRJ-1-1"),
                fake_auth_context,
            )


@pytest.mark.asyncio
async def test_update_issue_fields_parent_not_found_raises(
    fake_db_session, fake_auth_context
):
    # Arrange (coverage gap: parent existence validation)
    issue = _issue_obj()
    lookup = AsyncMock(side_effect=[issue, None])

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issue_service, "get_issue_by_id", lookup)
        with pytest.raises(IssueParentNotFound):
            await issue_service.update_issue_fields(
                fake_db_session,
                "PRJ-1",
                "PRJ-1-1",
                UpdateIssueRequest(parent_id="PRJ-1-99"),
                fake_auth_context,
            )


@pytest.mark.asyncio
async def test_update_issue_fields_status_change_publishes_status_event(
    fake_db_session, fake_auth_context
):
    # Arrange (coverage gap: status transition notification path)
    issue = _issue_obj(status=Status.TODO)
    updated = _issue_obj(status=Status.IN_PROGRESS, reporter_id=issue.reporter_id)
    publish = AsyncMock()

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issue_service, "get_issue_by_id", AsyncMock(return_value=issue))
        mp.setattr(issue_service, "update_issue", AsyncMock(return_value=updated))
        mp.setattr(
            issue_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace(title="P")),
        )
        mp.setattr(
            issue_service,
            "_recipient_payload",
            AsyncMock(
                return_value={
                    "user_id": str(issue.reporter_id),
                    "username": "reporter",
                    "email": "r@example.com",
                }
            ),
        )
        mp.setattr(issue_service, "publish_notification", publish)

        # Act
        result = await issue_service.update_issue_fields(
            fake_db_session,
            "PRJ-1",
            "PRJ-1-1",
            UpdateIssueRequest(status=Status.IN_PROGRESS),
            fake_auth_context,
        )

    # Assert
    assert result.status == Status.IN_PROGRESS.value
    publish.assert_awaited_once()
    called_event = publish.await_args.args[0]
    assert called_event == issue_service.settings.KAFKA_EVENT_NOTIFICATION_ISSUE_STATUS


@pytest.mark.asyncio
async def test_update_issue_fields_priority_change_publishes_priority_event(
    fake_db_session, fake_auth_context
):
    # Arrange (coverage gap: priority transition notification path)
    issue = _issue_obj(priority=Priority.LOW)
    updated = _issue_obj(priority=Priority.CRITICAL, reporter_id=issue.reporter_id)
    publish = AsyncMock()

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issue_service, "get_issue_by_id", AsyncMock(return_value=issue))
        mp.setattr(issue_service, "update_issue", AsyncMock(return_value=updated))
        mp.setattr(
            issue_service,
            "get_project_by_id",
            AsyncMock(return_value=SimpleNamespace(title="P")),
        )
        mp.setattr(
            issue_service,
            "_recipient_payload",
            AsyncMock(
                return_value={
                    "user_id": str(issue.reporter_id),
                    "username": "reporter",
                    "email": "r@example.com",
                }
            ),
        )
        mp.setattr(issue_service, "publish_notification", publish)

        # Act
        result = await issue_service.update_issue_fields(
            fake_db_session,
            "PRJ-1",
            "PRJ-1-1",
            UpdateIssueRequest(priority=Priority.CRITICAL),
            fake_auth_context,
        )

    # Assert
    assert result.priority == Priority.CRITICAL.value
    publish.assert_awaited_once()
    called_event = publish.await_args.args[0]
    assert (
        called_event == issue_service.settings.KAFKA_EVENT_NOTIFICATION_ISSUE_PRIORITY
    )


@pytest.mark.asyncio
async def test_recipient_payload_falls_back_to_empty_email(fake_db_session):
    # Arrange / Act (coverage gap: recipient email fallback)
    user_id = uuid4()
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(issue_service, "get_member_email", AsyncMock(return_value=None))
        payload = await issue_service._recipient_payload(
            fake_db_session, "PRJ-1", user_id, "user"
        )

    # Assert
    assert payload["email"] == ""


def test_enum_value_handles_none_and_plain_values():
    # Arrange / Act / Assert (coverage gap: helper branch behavior)
    assert issue_service._enum_value(None) == ""
    assert issue_service._enum_value("raw") == "raw"
