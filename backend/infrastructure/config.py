import os
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: Literal["local", "mikrus"] = "local"

    # LLM
    openai_base_url: str = "http://localhost:1234/v1"
    openai_api_key: str = "lm-studio"
    model_name: str = "qwen/qwen3-4b"

    # Supabase / Postgres
    database_url: str | None = None
    supabase_url: str | None = None
    supabase_key: str | None = None

    # LangSmith (managed)
    langsmith_tracing: bool = False
    langsmith_endpoint: str = "https://api.smith.langchain.com"
    langsmith_api_key: str | None = None
    langsmith_project: str = "aasd"

    def export_langsmith_env(self) -> None:
        os.environ["LANGSMITH_TRACING"] = str(self.langsmith_tracing).lower()
        os.environ["LANGSMITH_ENDPOINT"] = self.langsmith_endpoint
        os.environ["LANGSMITH_PROJECT"] = self.langsmith_project
        if self.langsmith_api_key is not None and self.langsmith_api_key != "":
            os.environ["LANGSMITH_API_KEY"] = self.langsmith_api_key


@lru_cache
def get_settings() -> Settings:
    return Settings()
