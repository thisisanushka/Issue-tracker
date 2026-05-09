import json

from aiokafka import AIOKafkaProducer
from app.core.config import settings


class KafkaProducer:
    """Global async Kafka producer wrapper."""

    def __init__(self):
        self.producer = AIOKafkaProducer(bootstrap_servers=settings.KAFKA_BROKER)

    async def start(self):
        await self.producer.start()

    async def stop(self):
        await self.producer.stop()

    async def send(self, topic: str, body: dict) -> None:
        encoded = json.dumps(body).encode("utf-8")
        await self.producer.send_and_wait(topic, encoded)


kafka_producer = KafkaProducer()
