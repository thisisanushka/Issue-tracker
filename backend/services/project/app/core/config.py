from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

SERVICE_ROOT = Path(__file__).resolve().parents[2]
APP_ROOT = SERVICE_ROOT / "app"


class Settings(BaseSettings):
    PROJECT_NAME: str = "Project_Service"
    DB_USERNAME: str = "postgres"
    DB_PASSWORD: str = "postgres"
    DB_HOST: str = "localhost"
    DB_PORT: str = "5432"
    DB_NAME: str = "postgres_db"
    USER_SERVICE_JWKS_URL: str = "http://localhost:8003/.well-known/jwks.json"

    JWT_ALGORITHM: str = "RS256"
    JWT_EXPECTED_ISSUER: str = "user-service"
    JWT_EXPECTED_AUDIENCE: str = "microservices"
    ALLOWED_ORIGINS: list[str] = ["http://localhost:5173"]

    KAFKA_BROKER: str = "localhost:9092"
    KAFKA_TOPIC_SEARCH: str = "search"
    KAFKA_EVENT_SEARCH_ISSUE_CREATED: str = "issue.created"
    KAFKA_EVENT_SEARCH_PROJECT_CREATED: str = "project.created"

    DEBUG: bool = False

    model_config = SettingsConfigDict(
        env_file=(APP_ROOT / ".env", SERVICE_ROOT / ".env"),
        extra="ignore",
    )

    @model_validator(mode="before")
    def load_env_file(cls, values):
        for env_path in (APP_ROOT / ".env", SERVICE_ROOT / ".env"):
            if not env_path.exists():
                continue

            from dotenv import load_dotenv

            load_dotenv(env_path)
            break
        return values


settings = Settings()
