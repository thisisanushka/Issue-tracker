from fastapi import APIRouter

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("/")
async def search():
    """Placeholder search endpoint."""
    return {"message": "Search endpoint is working!"}
