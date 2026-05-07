"""Reusable patch utilities for user-service tests."""

from collections.abc import Generator
from contextlib import contextmanager
from typing import Any
from unittest.mock import patch


@contextmanager
def patch_object_attr(
    target: object, attribute: str, replacement: Any
) -> Generator[Any, None, None]:
    """Purpose: patch object attributes in a minimal context wrapper.

    Usage example: with patch_object_attr(settings, "COOKIE_SECURE", False): ...
    Dependency isolated: settings/global object access.
    Sync/async compatibility: both.
    """
    with patch.object(target, attribute, replacement) as mocked:
        yield mocked


@contextmanager
def patch_import_path(import_path: str, replacement: Any) -> Generator[Any, None, None]:
    """Purpose: patch imported module symbol by dotted path.

    Usage example:
    with patch_import_path("app.service.auth_service.get_user_by_email", mock)
    Dependency isolated: imported functions and third-party calls.
    Sync/async compatibility: both.
    """
    with patch(import_path, new=replacement) as mocked:
        yield mocked
