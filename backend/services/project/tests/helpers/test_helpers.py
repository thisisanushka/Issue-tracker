"""Shared test helper utilities for project-service unit tests."""

from collections.abc import Iterable
from contextlib import contextmanager
from typing import Any
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException


def assert_http_exception(
    exc: HTTPException, *, status_code: int, detail_contains: str | None = None
) -> None:
    """Purpose: reusable assertion helper for API-layer/domain exception checks.

    Usage example:
        assert_http_exception(exc,status_code=404,detail_contains="not found")
    Dependency isolated: FastAPI exception contract.
    Sync/async compatibility: sync.
    """
    assert exc.status_code == status_code
    if detail_contains is not None:
        assert detail_contains in str(exc.detail)


def assert_async_called_once_with(
    async_mock: AsyncMock, *args: Any, **kwargs: Any
) -> None:
    """Purpose: standard assertion for awaited repository/transport calls.

    Usage example: assert_async_called_once_with(kafka_send, "topic", event)
    Dependency isolated: async repo and event-publish dependencies.
    Sync/async compatibility: sync assertion over async mocks.
    """
    async_mock.assert_awaited_once_with(*args, **kwargs)


def assert_event_payload(
    payload: dict[str, Any], *, expected_event: str, required_keys: Iterable[str]
) -> None:
    """Purpose: validates event envelope type and required payload keys.

    Usage example:
    assert_event_payload(
        event, expected_event="issue.assigned", required_keys=["payload"]
    )
    Dependency isolated: event publishing/transformation logic.
    Sync/async compatibility: sync.
    """
    assert payload.get("event") == expected_event
    body = payload.get("payload", {})
    missing = [key for key in required_keys if key not in body]
    assert not missing, f"Missing required event payload keys: {missing}"


@contextmanager
def patched(target: str, **kwargs: Any):
    """Purpose: reusable patch context for replacing imported dependencies.
    Usage example:
    with patched("app.service.issue_service.publish_notification", new=mock)
    Dependency isolated: repo/service/global module imports.
    Sync/async compatibility: both.
    """
    with patch(target, **kwargs) as mocked:
        yield mocked
