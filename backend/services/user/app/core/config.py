"""Application settings for the user service.

Configuration values are loaded from environment variables and optional
service-level .env files for local development.
"""

from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed settings model for database, OAuth, JWT, and cookie values.

    Defaults are safe for local development and can be overridden by env vars.
    """

    PROJECT_NAME: str = "User_Service"
    DB_USERNAME: str = "postgres"
    DB_PASSWORD: str = "postgres"
    DB_HOST: str = "localhost"
    DB_PORT: str = "5432"
    DB_NAME: str = "user_db"

    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = ""

    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "http://localhost:8003/api/v1/auth/google/callback"
    GOOGLE_OAUTH_SCOPES: str = "openid email profile"

    # After OAuth, users are sent to these SPA URLs.
    # Match dev (localhost:5173) or prod origin.
    FRONTEND_SUCCESS_REDIRECT_URL: str = "http://localhost:5173"
    FRONTEND_ERROR_REDIRECT_URL: str = "http://localhost:5173"
    CORS_ORIGINS: str = "http://localhost:5173"

    JWT_ALGORITHM: str = "RS256"
    JWT_ISSUER: str = "user-service"
    JWT_AUDIENCE: str = "microservices"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    JWT_KEY_ID: str = "user-service-key-1"
    JWT_PRIVATE_KEY_PATH: str = ".secrets/jwt_private.pem"
    JWT_PUBLIC_KEY_PATH: str = ".secrets/jwt_public.pem"

    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: str = "lax"
    COOKIE_DOMAIN: str | None = None

    # Forgot-password emails link here; backend appends ?token=<reset_token>.
    # Dev: http://localhost:5173/reset-password — Prod: set to your public SPA, e.g.
    # https://issue-tracker.com/reset-password (override via env, not code).
    FRONTEND_RESET_PASSWORD_URL: str = "http://localhost:5173/reset-password"

    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 60

    KAFKA_BROKER: str = "localhost:9094"
    KAFKA_TOPIC_NOTIFICATIONS: str = "notifications"
    KAFKA_EVENT_AUTH_PASSWORD_RESET: str = "auth.password_reset_requested"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="before")
    def load_env_file(cls, values):
        """Load a service-root .env file before model validation.

        This keeps configuration behavior stable even when startup paths vary.
        """
        env_path = Path(__file__).parent.parent.parent.parent / ".env"
        if env_path.exists():
            from dotenv import load_dotenv

            load_dotenv(env_path)
        return values


settings = Settings()
