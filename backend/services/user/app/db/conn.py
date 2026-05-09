"""Database engine and session dependency configuration.

This module initializes the async SQLAlchemy engine and exposes a FastAPI
dependency for request-scoped sessions.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base

_SRC_DIR = Path(__file__).resolve().parent.parent
_SERVICE_ROOT = _SRC_DIR.parent

for _env in (_SERVICE_ROOT / ".env", _SRC_DIR / ".env", Path(".env")):
    load_dotenv(_env)

_pg_user = os.getenv("DB_USERNAME", "postgres")
_pg_pass = os.getenv("DB_PASSWORD", "postgres")
_pg_host = os.getenv("DB_HOST", "localhost")
_pg_port = os.getenv("DB_PORT", "5432")
_pg_db = os.getenv("DB_NAME", "postgres_db")

DATABASE_URL = (
    f"postgresql+asyncpg://{_pg_user}:{_pg_pass}@{_pg_host}:{_pg_port}/{_pg_db}"
)

Base = declarative_base()
_use_ssl = _pg_host not in ("localhost", "127.0.0.1", "postgres_db")
engine = create_async_engine(
    DATABASE_URL, connect_args={"ssl": "require" if _use_ssl else False}
)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db():
    """Yield an async database session for a single request.

    The session is always closed to avoid leaked connections.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
