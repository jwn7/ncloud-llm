from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "ncloud-llm"
    log_level: str = "INFO"

    llm_backend: Literal["ollama", "mock"] = "ollama"
    llm_model: str = "llama3.1"
    llm_max_tokens: int = 2048
    llm_timeout_seconds: float = 120.0

    ollama_base_url: str = "http://127.0.0.1:11434"

    internal_api_key: str = ""


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
