"""
Centralized app configuration, loaded from environment variables / .env.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- LLM (Anthropic) ---
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-5"

    # --- Google Places ---
    google_places_api_key: str = ""

    # --- OpenRouteService ---
    ors_api_key: str = ""

    # --- Cache ---
    redis_url: str = ""  # e.g. redis://redis:6379/0 -- empty = in-memory cache
    cache_ttl_seconds: int = 60 * 60 * 12  # 12h, places/routes don't change fast

    # --- App ---
    cors_origins: list[str] = ["http://localhost:3000"]
    environment: str = "development"

    @property
    def has_llm(self) -> bool:
        return bool(self.anthropic_api_key)

    @property
    def has_places(self) -> bool:
        return bool(self.google_places_api_key)

    @property
    def has_routing(self) -> bool:
        return bool(self.ors_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
