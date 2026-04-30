"""
API v1 router aggregator.
"""

from app.api.v1.issues import router as issue_router
from fastapi import APIRouter

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(issue_router)
