from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    GEMINI_API_KEY: str = ""
    TAVILY_API_KEY: str = ""
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    @field_validator("GEMINI_API_KEY", "TAVILY_API_KEY", mode="before")
    @classmethod
    def _strip_whitespace(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value


settings = Settings()
