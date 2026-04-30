from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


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
    DEBUG: bool = False

    model_config = SettingsConfigDict(env_file=".env")

    @model_validator(mode="before")
    def load_env_file(cls, values):
        env_path = Path(__file__).parent.parent.parent.parent / ".env"
        if env_path.exists():
            from dotenv import load_dotenv

            load_dotenv(env_path)
        return values


settings = Settings()
