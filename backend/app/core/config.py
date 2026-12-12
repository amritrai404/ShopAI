from __future__ import annotations

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Database
    database_url: str = "postgresql://shopai:shopai123@localhost:5432/shopai"

    # App
    app_name: str = "ShopAI"
    debug: bool = False

    # Uploads
    upload_dir: str = "/tmp/uploads"

    # Ollama / local AI
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"

    # RAG
    rag_index_dir: str = "/tmp/rag_index"
    embedding_model: str = "all-MiniLM-L6-v2"

    @field_validator("database_url", mode="before")
    @classmethod
    def _use_psycopg_driver(cls, value: str) -> str:
        """
        Render/Heroku bare `postgres://` ya `postgresql://` URLs dete hain.
        SQLAlchemy ko explicit driver chahiye, warna psycopg2 dhoondhta hai.
        Hamare paas psycopg (v3) installed hai, isliye rewrite karo.
        """
        if not isinstance(value, str):
            return value
        if value.startswith("postgres://"):
            return value.replace("postgres://", "postgresql+psycopg://", 1)
        if value.startswith("postgresql://"):
            return value.replace("postgresql://", "postgresql+psycopg://", 1)
        return value


settings = Settings()