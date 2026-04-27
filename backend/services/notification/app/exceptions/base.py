"""Base exception class for the notification service.
1. DEFINING A CUSTOM EXCEPTION
   Create it in the relevant domain file (auth.py, user.py, etc.)
   and inherit from AppException:

       from app.exceptions.base import AppException

       class MyError(AppException):
           def __init__(self, ...):
               super().__init__(message="Something went wrong", status_code=400)

2. RAISING AN EXCEPTION
   Raise from the repo or service layer — never construct HTTP responses there:

       raise MyError(...)

3. HOW IT REACHES THE CLIENT
   handlers.py registers a global FastAPI exception handler that catches any
   AppException and converts it to a JSON response automatically:

       { "detail": "Something went wrong" }   →  HTTP 400

   You do NOT need try/except in your endpoints.

4. ADDING A NEW DOMAIN FILE
   - Create app/exceptions/<domain>.py
   - Import AppException from base
   - Define your exceptions
   - Import them in your repo/service files as needed
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""


class AppException(Exception):
    """Base exception for all notification service domain errors.

    All custom exceptions should inherit from this class and call
    super().__init__(message=..., status_code=...).

    Attributes:
        message:     Human-readable error description returned in the response body.
        status_code: HTTP status code that the exception handler will use.
    """

    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)
