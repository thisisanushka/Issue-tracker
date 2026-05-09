"""Search logic: index documents into Meilisearch from Kafka events."""

from app.core.config import settings
from app.core.logger import logger
from fastapi import HTTPException
from meilisearch_python_sdk import AsyncClient
from meilisearch_python_sdk.models.settings import MinWordSizeForTypos, TypoTolerance

SEARCH_INDEX = "search"


async def configure_index() -> None:
    """Apply fuzzy/typo-tolerance settings to the Meilisearch index."""
    async with AsyncClient(settings.MEILI_HOST, settings.MEILI_MASTER_KEY) as client:
        index = await client.get_or_create_index(SEARCH_INDEX, primary_key="id")
        await index.update_searchable_attributes(["title", "description"])
        await index.update_typo_tolerance(
            TypoTolerance(
                enabled=True,
                min_word_size_for_typos=MinWordSizeForTypos(one_typo=3, two_typos=6),
            )
        )
        logger.info("Search index configured with fuzzy/typo-tolerance settings")


async def index_document(document: dict) -> None:
    """Upsert a single document into the Meilisearch search index."""
    async with AsyncClient(settings.MEILI_HOST, settings.MEILI_MASTER_KEY) as client:
        index = await client.get_or_create_index(SEARCH_INDEX, primary_key="id")
        await index.add_documents([document])


async def handle_event(event: dict) -> None:
    """
    Route a Kafka event to the correct indexing handler.

    Expected shape: {"event": "<event_name>", "payload": {...}}
    """
    event_name = event.get("event")
    payload = event.get("payload", {})

    project_events = {settings.KAFKA_EVENT_SEARCH_PROJECT_CREATED, "project.index"}
    issue_events = {settings.KAFKA_EVENT_SEARCH_ISSUE_CREATED, "issue.index"}

    if event_name in project_events:
        document = {
            "id": payload["project_id"],
            "title": payload.get("title", ""),
            "description": payload.get("description", ""),
            "type": "project",
        }
        await index_document(document)
        logger.info("Indexed project document: id={}", document["id"])

    elif event_name in issue_events:
        document = {
            "id": payload["issue_id"],
            "project_id": payload.get("project_id", ""),
            "title": payload.get("title", ""),
            "description": payload.get("description", ""),
            "type": "issue",
        }
        await index_document(document)
        logger.info("Indexed issue document: id={}", document["id"])

    else:
        logger.warning("Received unknown event: {}", event_name)


async def search_query(query: str) -> list[dict]:
    """Perform a search query against the Meilisearch index."""
    try:
        async with AsyncClient(
            settings.MEILI_HOST, settings.MEILI_MASTER_KEY
        ) as client:
            index = await client.get_or_create_index(SEARCH_INDEX, primary_key="id")
            results = await index.search(query)
            return results.hits
    except Exception as exc:
        logger.exception("Unexpected error during search: {}", exc)
        raise HTTPException(status_code=500, detail="Internal search error") from exc
