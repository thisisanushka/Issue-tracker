"""Async testing helpers for project-service unit tests."""

from collections.abc import Awaitable
from typing import Any
from unittest.mock import AsyncMock


def make_async_result(value: Any) -> AsyncMock:
    """Purpose: create AsyncMock with deterministic await return value.

    Usage example: repos.get_project_by_id = make_async_result(project_obj)
    Dependency isolated: async repository and event transport calls.
    Sync/async compatibility: async.
    """
    mocked = AsyncMock()
    mocked.return_value = value
    return mocked


def make_async_error(exc: Exception) -> AsyncMock:
    """Purpose: create AsyncMock that raises when awaited.

    Usage example: kafka_send = make_async_error(RuntimeError("broker down"))
    Dependency isolated: failure branches for async dependencies.
    Sync/async compatibility: async.
    """
    mocked = AsyncMock()
    mocked.side_effect = exc
    return mocked


async def resolve(awaitable: Awaitable[Any]) -> Any:
    """Purpose: explicit async resolver helper for dynamic awaitables.

    Usage example: output = await resolve(service_call())
    Dependency isolated: generic coroutine execution.
    Sync/async compatibility: async.
    """
    return await awaitable
