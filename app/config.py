"""Application Configuration using Pydantic Settings."""

from functools import lru_cache
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Resolution Engine Settings."""

    # LLM Settings
    LLM_PROVIDER: Literal["mock", "ollama", "openai_compatible"] = "mock"
    LLM_BASE_URL: str = "http://localhost:11434/v1"
    LLM_API_KEY: str = "ollama"
    LLM_MODEL: str = "qwen2.5:7b-instruct"
    LLM_TEMPERATURE: float = 0.1
    LLM_TIMEOUT_SECONDS: float = 60.0
    LLM_MAX_TOKENS: int = 1024

    # Embedding Settings
    EMBEDDING_PROVIDER: Literal["mock", "ollama", "openai_compatible"] = "mock"
    EMBEDDING_BASE_URL: str = "http://localhost:11434/api/embeddings"
    EMBEDDING_MODEL: str = "nomic-embed-text"
    EMBEDDING_TIMEOUT_SECONDS: float = 30.0

    # System & Memory Settings
    CACHE_SIMILARITY_THRESHOLD: float = 0.82
    MAX_AGENT_STEPS: int = 5
    DATABASE_PATH: str = "data/app.db"
    KNOWLEDGE_BASE_DIR: str = "knowledge_base"
    TRACE_PATH: str = "data/traces.jsonl"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache()
def get_settings() -> Settings:
    """Return cached application settings singleton."""
    return Settings()
