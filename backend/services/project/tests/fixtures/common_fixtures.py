"""Reusable fixture builders for project/issue/comment unit tests."""

from datetime import UTC, datetime

import pytest


@pytest.fixture
def fake_project_payload() -> dict[str, str]:
    """Purpose: stable fake project payload for service orchestration tests.

    Usage example: payload = fake_project_payload
    Dependency isolated: project create/list/detail input boundaries.
    Sync/async compatibility: both.
    """
    return {
        "project_id": "PRJ-1",
        "title": "Test Project",
        "description": "Project for unit infrastructure",
    }


@pytest.fixture
def fake_issue_payload() -> dict[str, object]:
    """Purpose: reusable fake issue payload for create/update flows.

    Usage example: issue = fake_issue_payload
    Dependency isolated: issue service request/response transformation paths.
    Sync/async compatibility: both.
    """
    return {
        "issue_id": "PRJ-1-1",
        "project_id": "PRJ-1",
        "title": "Broken login",
        "description": "Cannot refresh token",
        "status": "todo",
        "priority": "low",
        "due_date": datetime.now(UTC),
    }


@pytest.fixture
def fake_comment_payload() -> dict[str, str]:
    """Purpose: fake comment payload including mention text.

    Usage example: comment = fake_comment_payload
    Dependency isolated: comment creation and mention parser integration.
    Sync/async compatibility: both.
    """
    return {
        "comment_id": "c5be9849-3f47-49fb-b4ef-66ef59567d57",
        "body": "Please review this update @developer",
    }


@pytest.fixture
def fake_event_payload() -> dict[str, object]:
    """Purpose: canonical notification/search event envelope payload.

    Usage example: event_payload = fake_event_payload
    Dependency isolated: Kafka publisher payload contracts.
    Sync/async compatibility: both.
    """
    return {
        "actor": {
            "user_id": "93c3df91-3f0e-4b59-a5f2-c70dd930b8d2",
            "username": "project_owner",
            "email": "owner@example.com",
        },
        "project": {"project_id": "PRJ-1", "title": "Test Project"},
        "issue": {"issue_id": "PRJ-1-1", "title": "Broken login"},
    }
