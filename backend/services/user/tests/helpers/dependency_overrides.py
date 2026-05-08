"""FastAPI dependency override utilities for user-service unit tests."""

from collections.abc import Callable, Generator
from contextlib import contextmanager
from typing import Any

from fastapi import FastAPI


@contextmanager
def override_dependencies(
    app: FastAPI, replacements: dict[Callable[..., Any], Callable[..., Any]]
) -> Generator[None, None, None]:
    """Purpose: temporary dependency override context for isolated endpoint tests.

    Usage example: with override_dependencies(app, {get_db: fake_get_db}): ...
    Dependency isolated: FastAPI dependency injection graph.
    Sync/async compatibility: both (supports sync/async providers).
    """
    previous = dict(app.dependency_overrides)
    app.dependency_overrides.update(replacements)
    try:
        yield
    finally:
        app.dependency_overrides = previous
