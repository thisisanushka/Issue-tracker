"""
Seed Meilisearch with all projects and issues already in project_db.

Run AFTER seed_projects.py (projects/issues must exist in the DB).

The script reads from project_db and calls the Meilisearch REST API directly
so it works without the search service running — only Meilisearch must be up.

From infra/scripts after ``uv sync``: ``uv run python seed_search.py``
Or via seed_all.py which sets PYTHONPATH automatically.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import urllib.request
from pathlib import Path

from dotenv import load_dotenv

_SCRIPTS_DIR = Path(__file__).resolve().parent
_PROJECT_SVC = (
    _SCRIPTS_DIR / ".." / ".." / "backend" / "services" / "project"
).resolve()
_SEARCH_SVC = (_SCRIPTS_DIR / ".." / ".." / "backend" / "services" / "search").resolve()

if not (_PROJECT_SVC / "app").is_dir():
    raise RuntimeError(f"Expected project service at {_PROJECT_SVC!s} (missing app/).")

sys.path.insert(0, str(_PROJECT_SVC))
sys.path.insert(1, str(_SCRIPTS_DIR))

# Load project-service .env for DB creds, then search-service .env for Meili creds.
load_dotenv(_PROJECT_SVC / ".env")
load_dotenv(_SEARCH_SVC / "app" / ".env", override=False)

import app.db.schemas  # noqa: E402, F401
from app.db.conn import AsyncSessionLocal, engine  # noqa: E402
from app.db.schemas.issue import Issue  # noqa: E402
from app.db.schemas.project import Project  # noqa: E402
from sqlalchemy import select  # noqa: E402

# ---------------------------------------------------------------------------
# Meilisearch settings (fall back to defaults matching docker-compose)
# ---------------------------------------------------------------------------
MEILI_HOST = os.getenv("MEILI_HOST", "http://localhost:7700")
MEILI_MASTER_KEY = os.getenv("MEILI_MASTER_KEY", "meili_master_key")
SEARCH_INDEX = "search"


# ---------------------------------------------------------------------------
# Meilisearch helpers (stdlib urllib — no extra dep)
# ---------------------------------------------------------------------------


def _meili_request(method: str, path: str, body: object | None = None) -> dict:
    url = f"{MEILI_HOST}{path}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {MEILI_MASTER_KEY}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def _ensure_index() -> None:
    """Create the index if it doesn't exist and set searchable attributes."""
    try:
        _meili_request("POST", "/indexes", {"uid": SEARCH_INDEX, "primaryKey": "id"})
    except urllib.error.HTTPError as exc:
        if exc.code != 409:  # 409 = already exists, that's fine
            raise

    _meili_request(
        "PUT",
        f"/indexes/{SEARCH_INDEX}/settings/searchable-attributes",
        ["title", "description"],
    )
    _meili_request(
        "PATCH",
        f"/indexes/{SEARCH_INDEX}/settings/typo-tolerance",
        {
            "enabled": True,
            "minWordSizeForTypos": {"oneTypo": 3, "twoTypos": 6},
        },
    )


def _bulk_add(documents: list[dict]) -> None:
    if not documents:
        return
    # Meilisearch accepts up to a few thousand docs per call; chunk to be safe.
    CHUNK = 500
    for i in range(0, len(documents), CHUNK):
        chunk = documents[i : i + CHUNK]
        _meili_request(
            "POST",
            f"/indexes/{SEARCH_INDEX}/documents",
            chunk,
        )


# ---------------------------------------------------------------------------
# Read data from project_db
# ---------------------------------------------------------------------------


async def _fetch_documents() -> tuple[list[dict], list[dict]]:
    """Return (project_docs, issue_docs) formatted for Meilisearch."""
    async with AsyncSessionLocal() as session:
        projects_result = await session.execute(select(Project))
        projects = projects_result.scalars().all()

        issues_result = await session.execute(select(Issue))
        issues = issues_result.scalars().all()

    project_docs = [
        {
            "id": p.project_id,
            "title": p.title or "",
            "description": p.description or "",
            "type": "project",
        }
        for p in projects
        if p.project_id  # skip rows without a project_id (shouldn't happen post-seed)
    ]

    issue_docs = [
        {
            "id": i.issue_id,
            "project_id": i.project_id or "",
            "title": i.title or "",
            "description": i.description or "",
            "type": "issue",
        }
        for i in issues
        if i.issue_id
    ]

    return project_docs, issue_docs


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


async def seed() -> None:
    print(f"Connecting to Meilisearch at {MEILI_HOST} …")
    _ensure_index()

    project_docs, issue_docs = await _fetch_documents()

    print(f"Indexing {len(project_docs)} projects …")
    _bulk_add(project_docs)

    print(f"Indexing {len(issue_docs)} issues …")
    _bulk_add(issue_docs)

    total = len(project_docs) + len(issue_docs)
    print(
        f"Done. Queued {total} documents into Meilisearch index '{SEARCH_INDEX}' "
        f"({len(project_docs)} projects, {len(issue_docs)} issues)."
    )


async def main() -> None:
    try:
        await seed()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
