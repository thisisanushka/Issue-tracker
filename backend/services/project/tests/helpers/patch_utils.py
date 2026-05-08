"""Reusable patch utilities for project-service tests."""

from collections.abc import Generator
from contextlib import contextmanager
from typing import Any
from unittest.mock import patch


@contextmanager
def patch_object_attr(
    target: object, attribute: str, replacement: Any
) -> Generator[Any, None, None]:
    """Purpose: patch object attributes (settings, singletons) for isolated tests.

    Usage example: with patch_object_attr(settings, "KAFKA_TOPIC_SEARCH","test-topic")
    Dependency isolated: module-level config/singletons.
    Sync/async compatibility: both.
    """
    with patch.object(target, attribute, replacement) as mocked:
        yield mocked


@contextmanager
def patch_import_path(import_path: str, replacement: Any) -> Generator[Any, None, None]:
    """Purpose: patch imported dependency by dotted module path.

    Usage example:
    with patch_import_path("app.service.comment_service.publish_notification", mock)
    Dependency isolated: repository/services and external transports.
    Sync/async compatibility: both.
    """
    with patch(import_path, new=replacement) as mocked:
        yield mocked
