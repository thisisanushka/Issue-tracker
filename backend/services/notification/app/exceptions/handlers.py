"""FastAPI exception handlers for the notification service.

Registers a global handler for AppException so that any domain exception
raised in the repo or service layer is automatically converted to an HTTP
JSON response — no try/except needed in endpoints.
"""

from app.exceptions.base import AppException
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


def register_exception_handlers(app: FastAPI) -> None:
    """Attach all domain exception handlers to the FastAPI app."""

    @app.exception_handler(AppException)
    async def app_exception_handler(
        request: Request, exc: AppException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
        )
