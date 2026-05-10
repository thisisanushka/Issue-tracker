"""Shared pytest fixtures for project-service unit tests."""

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
    """Purpose: isolated async DB session mock for project flows.

    Usage example: await fake_db_session.execute(stmt)
    Dependency isolated: SQLAlchemy AsyncSession.
    Sync/async compatibility: async (AsyncMock methods).
    """
    session = AsyncMock(name="project_db_session")
    session.execute = AsyncMock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.flush = AsyncMock()
    session.refresh = AsyncMock()
    session.add = MagicMock()
    return session


@pytest.fixture
def fake_auth_context() -> dict[str, str]:
    """Purpose: reusable authenticated principal for project/issue/comment logic.

    Usage example: current_user = fake_auth_context
    Dependency isolated: auth dependency/jwt decode path.
    Sync/async compatibility: both.
    """
    return {
        "sub": "93c3df91-3f0e-4b59-a5f2-c70dd930b8d2",
        "username": "project_owner",
        "email": "owner@example.com",
    }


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
