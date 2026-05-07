"""Async testing helpers for user-service unit tests."""

from collections.abc import Awaitable
from typing import Any
from unittest.mock import AsyncMock


def make_async_result(value: Any) -> AsyncMock:
    """Purpose: create AsyncMock that returns a value when awaited.

    Usage example: repo.get_user_by_email = make_async_result(fake_user)
    Dependency isolated: async repository/service dependencies.
    Sync/async compatibility: async.
    """
    mocked = AsyncMock()
    mocked.return_value = value
    return mocked


async def resolve(awaitable: Awaitable[Any]) -> Any:
    """Purpose: explicit async resolver helper for dynamic awaitables.

    Usage example: result = await resolve(service_fn())
    Dependency isolated: generic coroutine execution.
    Sync/async compatibility: async.
    """
    return await awaitable
