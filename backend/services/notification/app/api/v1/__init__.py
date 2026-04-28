"""Version 1 API router assembly for the notification service."""

from app.api.v1.notification import router as notification_router
from fastapi import APIRouter

router = APIRouter(prefix="/api/v1")
router.include_router(notification_router)
