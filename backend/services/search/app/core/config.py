from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Search_Service"
    MEILI_MASTER_KEY: str = "meili_master_key"
    MEILI_HOST: str = "http://localhost:7700"
    MEILI_PORT: int = 7700

    model_config = SettingsConfigDict(env_file=".env")

    @model_validator(mode="before")
    def load_env_file(cls, values):
        env_path = Path(__file__).parent.parent.parent.parent / ".env"
        if env_path.exists():
            from dotenv import load_dotenv

            load_dotenv(env_path)
        return values


settings = Settings()
