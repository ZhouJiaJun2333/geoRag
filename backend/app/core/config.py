from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "GeoRag"
    env: str = "dev"
    debug: bool = True
    db_echo: bool = False
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_pool_recycle_seconds: int = 3600

    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_user: str = "georag"
    db_password: str = "georag_pass"
    db_name: str = "georag"

    redis_url: str = "redis://127.0.0.1:6379/0"
    celery_broker_url: str = "redis://127.0.0.1:6379/1"
    celery_result_backend: str = "redis://127.0.0.1:6379/2"

    qdrant_url: str = "http://127.0.0.1:6333"
    qdrant_api_key: str | None = None

    ollama_base_url: str = "http://127.0.0.1:11434"
    embed_model: str = "bge-m3:latest"
    embedding_dim: int = 1024
    default_chat_model: str = "gemma3:4b"

    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440

    upload_dir: str = "./uploads"
    cors_origins: str = "http://localhost:5173"

    # Reranker (cross-encoder over retriever candidates)
    rerank_model: str = "BAAI/bge-reranker-v2-m3"
    rerank_device: str = "auto"       # "auto" | "cuda" | "cpu"
    rerank_candidate_factor: int = 2  # oversample factor: retriever fetches top_k * factor before rerank
    rerank_default_enabled: bool = False

    # Hybrid retrieval fusion weights & thresholds
    rag_weight_vector: float = 1.0
    rag_weight_bm25: float = 0.8
    rag_weight_qa: float = 1.2        # QA questions are human-authored — weigh them up
    rag_qa_k: int = 10                # per-channel_k override for QA (QA corpus is smaller)
    rag_min_rrf: float = 0.0          # drop fused candidates below this score (0 = off)
    rag_min_vector_score: float = 0.25
    rag_min_qa_score: float = 0.30
    rag_context_max_chars: int = 3200
    # RAG relevance gate: prevents unrelated prompts from receiving arbitrary
    # citations just because a KB is selected in the chat UI.
    rag_gate_enabled: bool = True
    rag_gate_min_overlap: float = 0.16
    rag_gate_min_rrf: float = 0.020
    rag_gate_strong_rrf: float = 0.038
    rag_gate_min_vector: float = 0.52
    rag_gate_min_qa: float = 0.50
    rag_direct_qa_min_score: float = 0.72

    # LLM keep-alive (Ollama): how long to keep a model resident between calls.
    ollama_keep_alive: str = "30m"
    # Warm models during app startup to avoid first-request latency spike.
    warm_models_on_start: bool = True
    warm_reranker_on_start: bool = False

    # QA enrichment is useful but expensive. Keep it manual by default so
    # normal ingest stays focused on parse/chunk/embed/index.
    qa_auto_generate_on_ingest: bool = False

    # PDF parsing
    pdf_parser: str = "mineru"  # "mineru" | "legacy"
    mineru_output_dir: str = "./mineru_out"
    mineru_lang: str = "ch"
    mineru_backend: str = "pipeline"  # "pipeline" (CPU-safe) | "vlm-*" | "hybrid-*"
    mineru_parse_method: str = "auto"  # "auto" | "ocr" | "txt"
    hf_endpoint: str = "https://hf-mirror.com"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def sqlalchemy_database_uri(self) -> str:
        return (
            f"mysql+aiomysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"
        )

    @property
    def alembic_database_uri(self) -> str:
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
