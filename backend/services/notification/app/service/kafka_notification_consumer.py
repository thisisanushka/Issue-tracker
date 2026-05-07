import json

from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from app.core.config import settings
from app.core.logger import logger
from app.db.conn import AsyncSessionLocal
from app.service.notification_event_handler import handle_notification_event


class KafkaNotificationConsumer:
    """Consumes the notifications topic.

    Commits offset only after successful handling.
    """

    def __init__(self) -> None:
        self.consumer: AIOKafkaConsumer | None = None
        self._dlq_producer: AIOKafkaProducer | None = None

    async def start(self) -> None:
        self.consumer = AIOKafkaConsumer(
            settings.KAFKA_TOPIC_NOTIFICATIONS,
            bootstrap_servers=settings.KAFKA_BROKER,
            group_id=settings.KAFKA_GROUP_ID,
            auto_offset_reset="earliest",
            enable_auto_commit=False,
        )
        await self.consumer.start()

    async def stop(self) -> None:
        if self.consumer is not None:
            await self.consumer.stop()
            self.consumer = None
        if self._dlq_producer is not None:
            await self._dlq_producer.stop()
            self._dlq_producer = None

    async def _ensure_dlq_producer(self) -> AIOKafkaProducer:
        if self._dlq_producer is None:
            self._dlq_producer = AIOKafkaProducer(
                bootstrap_servers=settings.KAFKA_BROKER,
            )
            await self._dlq_producer.start()
        return self._dlq_producer

    async def _publish_dlq(self, raw_value: bytes, error_message: str) -> None:
        topic = settings.KAFKA_TOPIC_NOTIFICATIONS_DLQ
        try:
            producer = await self._ensure_dlq_producer()
            try:
                original = json.loads(raw_value.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                original = {"_raw": raw_value.decode("utf-8", errors="replace")}
            envelope = {"error": error_message, "original": original}
            payload = json.dumps(envelope, default=str).encode("utf-8")
            await producer.send_and_wait(topic, payload)
            logger.info(
                "DLQ publish succeeded | topic={} | error_preview={}",
                topic,
                error_message[:300],
            )
        except Exception:
            logger.exception(
                "DLQ publish failed; message not in DLQ | topic={}",
                topic,
            )

    async def consume(self) -> None:
        if self.consumer is None:
            raise RuntimeError("Kafka consumer not started")
        logger.info(
            "Notification Kafka consumer started, topic={}",
            settings.KAFKA_TOPIC_NOTIFICATIONS,
        )
        try:
            async for msg in self.consumer:
                raw = msg.value
                try:
                    data = json.loads(raw.decode("utf-8"))
                    logger.info("Notification event: {}", data.get("event"))
                    async with AsyncSessionLocal() as db:
                        await handle_notification_event(db, data)
                    await self.consumer.commit()  # type: ignore[union-attr]
                except Exception as exc:
                    logger.exception("Notification handler failed: {}", exc)
                    await self._publish_dlq(raw, str(exc))
                    await self.consumer.commit()  # type: ignore[union-attr]
        except Exception as exc:
            logger.exception("Notification consumer loop crashed: {}", exc)
            raise


kafka_notification_consumer = KafkaNotificationConsumer()
