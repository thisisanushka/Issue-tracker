"""Version 1 API router assembly for the user service."""

from app.api.v1.auth import router as auth_router
from fastapi import APIRouter

router = APIRouter(prefix="/api/v1")
router.include_router(auth_router)
