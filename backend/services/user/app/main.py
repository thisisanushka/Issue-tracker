"""FastAPI application entrypoint for the user service.

Configures startup lifecycle, CORS, versioned routers, and public health/JWKS
endpoints.
"""

from contextlib import asynccontextmanager

import app.db.schemas  # noqa: F401 — load models so Base.metadata is populated
from app.api.v1 import router as v1_router
from app.core.config import settings
from app.core.security import build_jwks
from app.db.conn import Base, engine
from app.exceptions.handlers import register_exception_handlers
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database schema and lightweight startup migrations.

    Executed once at app startup to ensure required auth-related structures
    exist.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(
            text("ALTER TABLE users ADD COLUMN IF NOT EXISTS google_sub VARCHAR")
        )
        await conn.execute(
            text(
                "CREATE UNIQUE INDEX IF NOT EXISTS ix_users_google_sub "
                "ON users (google_sub)"
            )
        )
        await conn.execute(
            text(
                "CREATE UNIQUE INDEX IF NOT EXISTS ix_users_username "
                "ON users (username)"
            )
        )
        print("Database tables created")
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan,
)

cors_origins = [
    origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()
]

# Middleware for CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(v1_router)
register_exception_handlers(app)


@app.get("/health", tags=["Health Check"])
def health_check():
    """Return a simple service health status payload."""

    return {"code": 200, "status": "ok", "message": "User service started"}


@app.get("/.well-known/jwks.json", tags=["Auth"])
def jwks_well_known():
    """Expose public JWKS at the standard well-known path."""

    return build_jwks()
