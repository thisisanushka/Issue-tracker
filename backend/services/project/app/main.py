"""
FastAPI application for the project service.
"""

from contextlib import asynccontextmanager

import app.db.schemas  # noqa: F401 — load models so Base.metadata is populated
from app.api.v1.analytics import router as analytics_router
from app.api.v1.comments import router as comment_router
from app.api.v1.issues import router as issue_router
from app.api.v1.project import router as project_router
from app.core.config import settings
from app.core.logger import logger
from app.db.conn import Base, engine
from app.exceptions.handlers import register_exception_handlers
from app.service.kafka_producer import kafka_producer
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text


async def _apply_schema_patches(conn) -> None:
    """
    Idempotent DDL patches for columns/indexes added after initial schema.

    These guards (IF NOT EXISTS / IF NOT NULL) make startup safe for both
    fresh databases and existing ones that pre-date the column additions.
    Replace with Alembic migrations when a migration tool is adopted.
    """
    await conn.run_sync(Base.metadata.create_all)
    await conn.execute(
        text("ALTER TABLE comments ADD COLUMN IF NOT EXISTS project_id VARCHAR")
    )
    await conn.execute(
        text("ALTER TABLE comments ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP")
    )
    await conn.execute(
        text(
            "CREATE INDEX IF NOT EXISTS ix_comments_project_id ON comments (project_id)"
        )
    )
    await conn.execute(
        text(
            "CREATE INDEX IF NOT EXISTS ix_comments_deleted_at ON comments (deleted_at)"
        )
    )
    await conn.execute(
        text("ALTER TABLE comments ALTER COLUMN project_id SET NOT NULL")
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Apply schema patches and start the service."""
    async with engine.begin() as conn:
        await _apply_schema_patches(conn)
        logger.info("Database tables created successfully")
    await kafka_producer.start()
    logger.info("Kafka producer started")
    yield
    await kafka_producer.stop()
    logger.info("Kafka producer stopped")


app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan,
)

register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Route organization:

# Include routers
app.include_router(project_router, prefix="/api/v1/project")
app.include_router(issue_router, prefix="/api/v1/projects")
app.include_router(analytics_router, prefix="/api/v1/projects/analytics")
app.include_router(comment_router, prefix="/api/v1/projects")


@app.get("/health", tags=["Health Check"])
def health_check():
    """Health check endpoint."""
    return {"code": 200, "status": "ok", "message": "Project service started"}
