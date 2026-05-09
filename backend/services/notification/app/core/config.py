from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_APP_DIR = Path(__file__).resolve().parent.parent
_SERVICE_ROOT = _APP_DIR.parent


class Settings(BaseSettings):
    PROJECT_NAME: str = "Notification_Service"

    USER_SERVICE_JWKS_URL: str = "http://localhost:8003/.well-known/jwks.json"
    JWT_ALGORITHM: str = "RS256"
    JWT_EXPECTED_ISSUER: str = "user-service"
    JWT_EXPECTED_AUDIENCE: str = "microservices"

    DB_USERNAME: str = "postgres"
    DB_PASSWORD: str = "postgres"
    DB_HOST: str = "localhost"
    DB_PORT: str = "5432"
    DB_NAME: str = "postgres_db"

    KAFKA_BROKER: str = "localhost:9094"
    KAFKA_TOPIC_NOTIFICATIONS: str = "notifications"
    KAFKA_TOPIC_NOTIFICATIONS_DLQ: str = "notifications_dlq"
    KAFKA_GROUP_ID: str = "notification-service-group"
    KAFKA_MAX_PROCESS_ATTEMPTS: int = 3

    KAFKA_EVENT_NOTIFICATION_MEMBER_ADDED: str = "project.member_added"
    KAFKA_EVENT_NOTIFICATION_ISSUE_ASSIGNED: str = "issue.assigned"
    KAFKA_EVENT_NOTIFICATION_ISSUE_STATUS: str = "issue.status_changed"
    KAFKA_EVENT_NOTIFICATION_ISSUE_PRIORITY: str = "issue.priority_changed"
    KAFKA_EVENT_NOTIFICATION_COMMENT_MENTION: str = "comment.user_mentioned"
    KAFKA_EVENT_AUTH_PASSWORD_RESET: str = "auth.password_reset_requested"

    # SMTP Configuration
    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 1025
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    SMTP_FROM_NAME: str = "Notification Service"
    SMTP_USE_TLS: bool = False
    SMTP_USE_STARTTLS: bool = False
    SMTP_TIMEOUT_SECONDS: int = 30
    SMTP_MAX_ATTEMPTS: int = 3

    model_config = SettingsConfigDict(
        env_file=(str(_SERVICE_ROOT / ".env"), str(_APP_DIR / ".env"), ".env"),
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_smtp_security(self):
        if self.SMTP_USE_TLS and self.SMTP_USE_STARTTLS:
            msg = "Configure either SMTP_USE_TLS or SMTP_USE_STARTTLS, not both"
            raise ValueError(msg)

        if self.SMTP_USE_TLS and self.SMTP_PORT != 465:
            raise ValueError("Implicit TLS requires SMTP_PORT=465")

        if self.SMTP_USE_STARTTLS and self.SMTP_PORT != 587:
            raise ValueError("STARTTLS requires SMTP_PORT=587")

        return self


settings = Settings()
