from contextlib import asynccontextmanager

import app.db.schemas  # noqa: F401 — load models so Base.metadata is populated
from app.api.v1.analytics import router as analytics_router
from app.api.v1.project import router as project_router
from app.core.config import settings
from app.db.conn import Base, engine
from app.exceptions.handlers import register_exception_handlers
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        print("Database tables created")
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan,
)

register_exception_handlers(app)

# Middleware for CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(project_router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1")


@app.get("/health", tags=["Health Check"])
def health_check():
    return {"code": 200, "status": "ok", "message": "Project service started"}
