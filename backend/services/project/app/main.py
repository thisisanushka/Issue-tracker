"""
FastAPI application for the project service.
"""

from contextlib import asynccontextmanager

import app.db.schemas  # noqa: F401 — load models so Base.metadata is populated
from app.api.v1.analytics import router as analytics_router
from app.api.v1.issues import router as issue_router
from app.api.v1.project import router as project_router
from app.core.config import settings
from app.core.logger import logger
from app.db.conn import Base, engine
from app.exceptions.handlers import register_exception_handlers
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create DB tables on startup."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created successfully")
    yield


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


# Include routers
app.include_router(project_router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1/projects")
app.include_router(issue_router, prefix="/api/v1/projects")


@app.get("/health", tags=["Health Check"])
def health_check():
    """Health check endpoint."""
    return {"code": 200, "status": "ok", "message": "Project service started"}
