"""Application configuration via environment variables."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All runtime configuration loaded from environment / .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Google AI
    google_api_key: str = Field(..., description="Google Generative AI API key")
    gemini_model: str = Field("gemini-2.0-flash", description="Gemini model name")
    llm_temperature: float = Field(0.3, ge=0.0, le=1.0)
    llm_max_tokens: int = Field(1024, gt=0)

    # FastAPI
    app_env: str = Field("development", pattern="^(development|staging|production)$")
    app_host: str = Field("0.0.0.0")
    app_port: int = Field(8000, gt=0, lt=65536)
    app_workers: int = Field(1, gt=0)
    log_level: str = Field("INFO")

    # Metrics
    enable_metrics: bool = Field(True)
    metrics_port: int = Field(9090, gt=0, lt=65536)

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance (singleton)."""
    return Settings()  # type: ignore[call-arg]
