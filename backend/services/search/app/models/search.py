from pydantic import BaseModel


class SearchResult(BaseModel):
    id: str
    title: str | None = None
    description: str | None = None
    type: str | None = None
    project_id: str | None = None


class SearchResponse(BaseModel):
    results: list[SearchResult]
