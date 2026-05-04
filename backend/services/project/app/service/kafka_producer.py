import json

from aiokafka import AIOKafkaProducer
from app.core.config import settings


class MessagingFactory:
    """
    a factory to create a formated event for the all services.
    with the specified event name and the payload.
    """

    def __call__(self, event_name: str, payload: dict) -> dict:
        return {"event": event_name, "payload": payload}


class KafkaProducer:
    """A global Kafka producer wrapper using aiokafka."""

    def __init__(self):
        self.producer = AIOKafkaProducer(bootstrap_servers=settings.KAFKA_BROKER)

    async def start(self):
        await self.producer.start()

    async def stop(self):
        await self.producer.stop()

    async def send(self, topic: str, body: MessagingFactory) -> None:
        if isinstance(body, dict):
            body = json.dumps(body).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        await self.producer.send_and_wait(topic, body)


messaging_factory = MessagingFactory()
kafka_producer = KafkaProducer()
