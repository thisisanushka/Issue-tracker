import asyncio
from contextlib import asynccontextmanager

import app.db.schemas  # noqa: F401 — register Notification on Base.metadata
from app.api.v1 import router as v1_router
from app.core.config import settings
from app.core.logger import logger
from app.db.conn import Base, engine
from app.exceptions.handlers import register_exception_handlers
from app.service.kafka_notification_consumer import kafka_notification_consumer
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def _on_consume_task_done(task: asyncio.Task) -> None:
    if not task.cancelled() and task.exception():
        logger.error("Kafka notification consume task died: {}", task.exception())


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Notification database tables ensured (create_all)")

    await kafka_notification_consumer.start()
    logger.info("Notification Kafka consumer connected")
    consume_task = asyncio.create_task(kafka_notification_consumer.consume())
    consume_task.add_done_callback(_on_consume_task_done)
    logger.info("Notification Kafka consume loop task started")

    yield

    consume_task.cancel()
    try:
        await consume_task
    except asyncio.CancelledError:
        pass
    await kafka_notification_consumer.stop()
    logger.info("Notification Kafka consumer stopped")


app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan,
)

register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(v1_router)


@app.get("/health", tags=["Health Check"])
def health_check():
    return {"code": 200, "status": "ok", "message": "Notification service started"}
