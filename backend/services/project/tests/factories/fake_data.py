"""Small fake-data factories for project-service unit tests."""

from uuid import uuid4


def build_fake_project(*, title: str = "Unit Project") -> dict[str, str]:
    """Purpose: project payload factory for project-service orchestration tests.

    Usage example: project = build_fake_project(title="Billing")
    Dependency isolated: repository/model construction in service code.
    Sync/async compatibility: both.
    """
    return {
        "project_id": f"PRJ-{str(uuid4())[:4].upper()}",
        "title": title,
        "description": "Factory-generated project payload",
    }


def build_fake_issue(*, project_id: str = "PRJ-1") -> dict[str, str]:
    """Purpose: issue payload factory for issue service test setup.

    Usage example: issue = build_fake_issue(project_id="BILL-1")
    Dependency isolated: issue transformation and event payload generation.
    Sync/async compatibility: both.
    """
    return {
        "issue_id": f"{project_id}-1",
        "project_id": project_id,
        "title": "Factory issue",
        "description": "Factory issue description",
        "status": "todo",
        "priority": "low",
    }


def build_fake_comment(*, body: str = "Hello @developer") -> dict[str, str]:
    """Purpose: comment payload factory for comment/mention unit setup.

    Usage example: comment = build_fake_comment(body="Please check @alice")
    Dependency isolated: mention parsing + comment service fanout.
    Sync/async compatibility: both.
    """
    return {
        "id": str(uuid4()),
        "body": body,
    }


def build_fake_notification_event(*, event_name: str) -> dict[str, object]:
    """Purpose: event-envelope payload factory for Kafka publish assertions.

    Usage example: evt = build_fake_notification_event(event_name="issue.assigned")
    Dependency isolated: notification event composition and transport layer.
    Sync/async compatibility: both.
    """
    return {
        "event": event_name,
        "payload": {
            "actor": {
                "user_id": str(uuid4()),
                "username": "actor",
                "email": "a@example.com",
            },
            "project": {"project_id": "PRJ-1", "title": "Unit Project"},
            "issue": {"issue_id": "PRJ-1-1", "title": "Factory issue"},
        },
    }
