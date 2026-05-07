"""Version 1 API router assembly for the notification service."""

from app.api.v1.notification import router as notification_router
from app.api.v1.notification_feed import router as notification_feed_router
from fastapi import APIRouter

router = APIRouter(prefix="/api/v1")
router.include_router(notification_router)
router.include_router(notification_feed_router)
