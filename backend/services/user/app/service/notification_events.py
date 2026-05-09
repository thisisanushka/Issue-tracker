"""Build and publish notification envelopes to the notifications Kafka topic."""

from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from app.core.config import settings
from app.core.logger import logger
from app.service.kafka_producer import kafka_producer


def build_notification_envelope(
    event_type: str, payload: dict[str, Any]
) -> dict[str, Any]:
    return {
        "event": event_type,
        "payload": payload,
        "meta": {
            "schema_version": 1,
            "event_id": str(uuid4()),
            "occurred_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        },
    }


async def publish_notification(event_type: str, payload: dict[str, Any]) -> None:
    """Publish to the notifications topic. Failures are logged; caller is unaffected."""
    try:
        body = build_notification_envelope(event_type, payload)
        await kafka_producer.send(settings.KAFKA_TOPIC_NOTIFICATIONS, body)
    except Exception as exc:
        logger.error("Failed to publish notification event {}: {}", event_type, exc)
