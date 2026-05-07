"""Shared test helper utilities for user-service unit tests."""

from collections.abc import Awaitable, Iterable
from contextlib import contextmanager
from typing import Any
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException


def assert_http_exception(
    exc: HTTPException, *, status_code: int, detail_contains: str | None = None
) -> None:
    """Purpose: reusable assertion helper for FastAPI auth/user exceptions.

    Usage example: assert_http_exception(exc, status_code=401, detail_contains="token")
    Dependency isolated: FastAPI HTTPException behavior.
    Sync/async compatibility: sync.
    """
    assert exc.status_code == status_code
    if detail_contains is not None:
        assert detail_contains in str(exc.detail)


def assert_async_called_once_with(
    async_mock: AsyncMock, *args: Any, **kwargs: Any
) -> None:
    """Purpose: concise assertion wrapper for async dependency interactions.

    Usage example: assert_async_called_once_with(repo.get_user_by_email, db, "a@b.com")
    Dependency isolated: repository/external async calls.
    Sync/async compatibility: sync assertion over async mocks.
    """
    async_mock.assert_awaited_once_with(*args, **kwargs)


def assert_mapping_has_keys(
    payload: dict[str, Any], required_keys: Iterable[str]
) -> None:
    """Purpose: validates event/token payload shape without brittle full equality.

    Usage example: assert_mapping_has_keys(payload, ["sub", "email"])
    Dependency isolated: response and payload transformation logic.
    Sync/async compatibility: sync.
    """
    missing = [key for key in required_keys if key not in payload]
    assert not missing, f"Missing required keys: {missing}"


async def await_result(awaitable: Awaitable[Any]) -> Any:
    """Purpose: explicit await helper for dynamic async call sites.

    Usage example: result = await await_result(service_call())
    Dependency isolated: generic async workflow orchestration.
    Sync/async compatibility: async.
    """
    return await awaitable


@contextmanager
def patched(target: str, **kwargs: Any):
    """Purpose: minimal patch utility for service-level dependency replacement.

    Usage example:
    with patched("app.service.auth_service.get_user_by_email", new=mock)
    Dependency isolated: module-level imports and third-party side effects.
    Sync/async compatibility: both.
    """
    with patch(target, **kwargs) as mocked:
        yield mocked
