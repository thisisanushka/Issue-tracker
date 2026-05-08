from unittest.mock import AsyncMock

import aiokafka
import pytest


class _DummyAIOKafkaProducer:
    def __init__(self, *args, **kwargs):
        pass

    async def start(self):
        return None

    async def stop(self):
        return None

    async def send_and_wait(self, *args, **kwargs):
        return None


aiokafka.AIOKafkaProducer = _DummyAIOKafkaProducer


from app.service import mention_parse, notification_events  # noqa: E402


def test_extract_mention_handles_deduplicates_case_insensitive_in_order():
    # Arrange (purpose: parser edge case for mention dedupe/order)
    text = "Hey @Alice please pair with @bob and @alice on this."

    # Act
    handles = mention_parse.extract_mention_handles(text)

    # Assert
    assert handles == ["Alice", "bob"]


def test_build_notification_envelope_contains_event_payload_and_meta():
    # Arrange / Act (purpose: event envelope shape validation)
    envelope = notification_events.build_notification_envelope(
        "issue.assigned", {"issue_id": "PRJ-1-1"}
    )

    # Assert
    assert envelope["event"] == "issue.assigned"
    assert envelope["payload"]["issue_id"] == "PRJ-1-1"
    assert envelope["meta"]["schema_version"] == 1
    assert "event_id" in envelope["meta"]
    assert "occurred_at" in envelope["meta"]


@pytest.mark.asyncio
async def test_publish_notification_kafka_failure_is_swallowed():
    # Arrange (purpose: fallback logic when kafka publish fails)
    send_mock = AsyncMock(side_effect=RuntimeError("broker down"))

    # Act (should not raise)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(notification_events.kafka_producer, "send", send_mock)
        await notification_events.publish_notification("evt", {"k": "v"})

    # Assert
    send_mock.assert_awaited_once()
