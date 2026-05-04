"""
Seed the user service database (user_db) with fixed test accounts.

Loads DB settings from backend/services/user/.env when present.

From this directory (after `uv sync`): `uv run python seed_users.py`
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv

_SCRIPTS_DIR = Path(__file__).resolve().parent
_USER_SVC = (_SCRIPTS_DIR / ".." / ".." / "backend" / "services" / "user").resolve()
_APP_DIR = _USER_SVC / "app"
if not _APP_DIR.is_dir():
    raise RuntimeError(
        f"Expected user service at {_USER_SVC!s} (missing app/). "
        "Run from project-3/infra/scripts or set PYTHONPATH to that service root."
    )
sys.path.insert(0, str(_USER_SVC))
sys.path.insert(1, str(_SCRIPTS_DIR))

load_dotenv(_USER_SVC / ".env")

import app.db.schemas  # noqa: E402, F401
import bcrypt  # noqa: E402
from app.db.conn import AsyncSessionLocal, Base, engine  # noqa: E402
from app.db.schemas.user import User  # noqa: E402
from seed_data import SEED_PASSWORD, SEED_TEAM  # noqa: E402
from sqlalchemy import delete, text  # noqa: E402


def _hash_password(plain: str) -> str:
    """Same algorithm as user service `hash_password` (bcrypt)."""
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


async def ensure_user_schema() -> None:
    """Match user service startup: tables plus idempotent DDL.

    Safe when the ``users`` table does not exist yet.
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


async def seed() -> None:
    usernames = [u["username"] for u in SEED_TEAM]
    async with AsyncSessionLocal() as session:
        await session.execute(delete(User).where(User.username.in_(usernames)))
        for row in SEED_TEAM:
            session.add(
                User(
                    id=row["id"],
                    username=row["username"],
                    email=row["email"],
                    password=_hash_password(SEED_PASSWORD),
                    avatar=None,
                    google_sub=None,
                )
            )
        await session.commit()

    print(f"Seeded {len(SEED_TEAM)} users: {', '.join(usernames)}")
    print(f"  Password for each: {SEED_PASSWORD}")


async def main() -> None:
    try:
        await ensure_user_schema()
        await seed()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
