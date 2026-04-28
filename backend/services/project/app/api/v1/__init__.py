"""
API v1 router configuration.
"""

from app.api.v1.issues import router as issues_router
from fastapi import APIRouter

router = APIRouter(prefix="/api/v1")

router.include_router(issues_router)
