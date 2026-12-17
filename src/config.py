"""Configuration for the Python Documentation Assistant."""

import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

# Paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EVAL_DATA_DIR = DATA_DIR / "eval"
EVAL_RESULTS_DIR = EVAL_DATA_DIR / "results"


class Settings(BaseSettings):
    """Application settings."""

    # LLM Configuration
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"
    ollama_base_url: str = "http://localhost:11434"
    google_api_key: str = ""
    google_model: str = "gemini-3.5-flash-lite"

    # Embedding Model
    embedding_model: str = "BAAI/bge-small-en-v1.5"

    # Qdrant Configuration
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection_name: str = "python_docs"
    qdrant_docker_mode: bool = False  # Set to True when running in Docker

    # Reranker
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    use_reranker: bool = False

    # Chunking
    chunk_size_tokens: int = 300
    chunk_overlap_tokens: int = 50

    # Retrieval
    top_k: int = 5
    rrf_k: int = 60

    # Fine-tuning
    finetune_epochs: int = 3
    finetune_batch_size: int = 16
    finetune_learning_rate: float = 2e-5

    # Random Seed
    random_seed: int = 42

    # Python Versions
    python_versions: list[Literal["3.9", "3.12"]] = ["3.9", "3.12"]

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
