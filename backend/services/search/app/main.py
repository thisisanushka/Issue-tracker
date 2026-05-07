import asyncio
from contextlib import asynccontextmanager

from app.api.v1 import router as v1_router
from app.core.config import settings
from app.core.logger import logger
from app.service.kafka_consumer import kafka_search_consumer
from app.service.search import configure_index
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def _on_consume_task_done(task: asyncio.Task) -> None:
    if not task.cancelled() and task.exception():
        logger.error("Kafka consume task died: {}", task.exception())


@asynccontextmanager
async def lifespan(app: FastAPI):
    await kafka_search_consumer.start()
    await configure_index()
    consume_task = asyncio.create_task(kafka_search_consumer.consume())
    consume_task.add_done_callback(_on_consume_task_done)
    logger.info("Kafka consumer started")
    yield
    consume_task.cancel()
    try:
        await consume_task
    except asyncio.CancelledError:
        pass
    await kafka_search_consumer.stop()
    logger.info("Kafka consumer stopped")


app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan,
)

# Middleware for CORS configuration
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
    return {"code": 200, "status": "ok", "message": "Search service started"}
