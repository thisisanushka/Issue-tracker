"""Shared pytest fixtures for user-service unit tests."""

from collections.abc import Generator
from unittest.mock import AsyncMock, MagicMock

import pytest


def pytest_configure(config):
    """Mock aiokafka.AIOKafkaProducer before any app imports to prevent RuntimeError."""
    # Inject mocked producer before app imports during test collection
    import aiokafka

    aiokafka.AIOKafkaProducer = MagicMock()


@pytest.fixture
def fake_db_session() -> AsyncMock:
    """Purpose: isolated async DB session mock for service/repository tests.

    Usage example: await fake_db_session.commit()
    Dependency isolated: SQLAlchemy AsyncSession.
    Sync/async compatibility: async (AsyncMock methods).
    """
    session = AsyncMock(name="user_db_session")
    session.execute = AsyncMock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.flush = AsyncMock()
    session.refresh = AsyncMock()
    session.add = MagicMock()
    return session


@pytest.fixture
def fake_auth_context() -> dict[str, str]:
    """Purpose: reusable authenticated principal for user flows.

    Usage example: current_user = fake_auth_context
    Dependency isolated: JWT claim parsing and request auth state.
    Sync/async compatibility: both (plain dict payload).
    """
    return {
        "sub": "f3d3a2d5-c0ef-4f81-90d9-2a6c3f96cddb",
        "username": "demo_user",
        "email": "demo@example.com",
    }


@pytest.fixture
def fake_response_cookie_writer() -> MagicMock:
    """Purpose: captures cookie set/delete interactions.

    Usage example: set_auth_cookies(fake_response_cookie_writer, ...)
    Dependency isolated: FastAPI/Starlette response cookie API.
    Sync/async compatibility: sync.
    """
    response = MagicMock(name="response")
    response.set_cookie = MagicMock()
    response.delete_cookie = MagicMock()
    return response


@pytest.fixture
def dependency_override_guard() -> Generator[dict, None, None]:
    """Purpose: safe dependency-overrides lifecycle for FastAPI app tests.

    Usage example: with dependency_override_guard as overrides: overrides[dep]=fake
    Dependency isolated: app.dependency_overrides state.
    Sync/async compatibility: both.
    """
    from app.main import app

    previous = dict(app.dependency_overrides)
    try:
        yield app.dependency_overrides
    finally:
        app.dependency_overrides = previous
