from app.models.search import SearchResponse
from app.service.search import search_query
from fastapi import APIRouter, Query

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("/", response_model=SearchResponse)
async def search(
    q: str = Query(..., description="Search query string"),
) -> SearchResponse:
    results = await search_query(q)
    return SearchResponse(results=results)
