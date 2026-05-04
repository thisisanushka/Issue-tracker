import json

from aiokafka import AIOKafkaConsumer
from app.core.config import settings
from app.core.logger import logger
from app.service.search import handle_event


class KafkaSearchConsumer:
    """A Search Topic Kafka consumer wrapper."""

    def __init__(self, topic: str):
        self.consumer = AIOKafkaConsumer(
            topic,
            bootstrap_servers=settings.KAFKA_BROKER,
            group_id="search-service-group",
            auto_offset_reset="earliest",
        )

    async def start(self):
        await self.consumer.start()

    async def stop(self):
        await self.consumer.stop()

    async def consume(self) -> None:
        logger.info("Kafka consumer loop started, waiting for messages...")
        try:
            async for msg in self.consumer:
                try:
                    event = json.loads(msg.value)
                    logger.info("Received event: {}", event.get("event"))
                    await handle_event(event)
                except Exception as exc:
                    logger.exception("Failed to handle event: {}", exc)
        except Exception as exc:
            logger.exception("Kafka consumer loop crashed: {}", exc)
            raise


kafka_search_consumer = KafkaSearchConsumer(settings.KAFKA_TOPIC_SEARCH)
