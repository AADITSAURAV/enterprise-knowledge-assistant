from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"
    llm_temperature: float = 0.1

    fallback_provider: str = "anthropic"
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-sonnet-5"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"

    embedding_model_name: str = "all-MiniLM-L6-v2"
    chroma_persist_dir: str = "./data/chroma_db"
    chroma_collection_name: str = "company_documents"

    retrieval_top_k: int = 4
    retrieval_score_threshold: float | None = None
    chunk_size: int = 1000
    chunk_overlap: int = 150

    database_url: str = "sqlite:///./data/app.db"
    cors_origins: str = "http://localhost:5173"
    app_env: str = "development"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
