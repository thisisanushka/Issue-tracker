from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_APP_DIR = Path(__file__).resolve().parent.parent
_SERVICE_ROOT = _APP_DIR.parent


class Settings(BaseSettings):
    PROJECT_NAME: str = "Notification_Service"
    DB_USERNAME: str = "postgres"
    DB_PASSWORD: str = "postgres"
    DB_HOST: str = "localhost"
    DB_PORT: str = "5432"
    DB_NAME: str = "postgres_db"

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
