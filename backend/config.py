"""
Application Configuration
Loads settings from environment variables / .env file.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ── Database ─────────────────────────────────────────────────────────────
    database_url: str = "postgresql://postgres:password@localhost:5432/interview_agent"

    # ── Ollama ────────────────────────────────────────────────────────────────
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b"
    ollama_embed_model: str = "nomic-embed-text"

    # ── ChromaDB ──────────────────────────────────────────────────────────────
    chromadb_persist_dir: str = "./chromadb_data"

    # ── RAG ───────────────────────────────────────────────────────────────────
    chunk_size: int = 1000       # characters per chunk
    chunk_overlap: int = 100     # characters of overlap between chunks
    rag_top_k: int = 3           # top-K results returned by similarity search

    # ── Interview ─────────────────────────────────────────────────────────────
    max_questions: int = 8       # number of interview questions per session

    # ── CORS ──────────────────────────────────────────────────────────────────
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
