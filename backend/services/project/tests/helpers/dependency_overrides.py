"""FastAPI dependency override utilities for project-service unit tests."""

from collections.abc import Callable, Generator
from contextlib import contextmanager
from typing import Any

from fastapi import FastAPI


@contextmanager
def override_dependencies(
    app: FastAPI, replacements: dict[Callable[..., Any], Callable[..., Any]]
) -> Generator[None, None, None]:
    """Purpose: context manager for dependency-injection overrides in unit tests.

    Usage example: with override_dependencies(app,{get_current_user_dep: fake_user_dep})
    Dependency isolated: FastAPI DI layer (db/auth providers).
    Sync/async compatibility: both.
    """
    previous = dict(app.dependency_overrides)
    app.dependency_overrides.update(replacements)
    try:
        yield
    finally:
        app.dependency_overrides = previous
