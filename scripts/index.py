"""
Indexing script for Python documentation.

This script loads processed chunks, generates embeddings, and indexes them
into Qdrant and BM25.

Usage:
    python scripts/index.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import PROCESSED_DATA_DIR, settings
from src.retrieval import EmbeddingModel, QdrantStore, BM25Index


def load_chunks(version: str) -> list[dict]:
    """Load chunks from JSONL file."""
    file_path = PROCESSED_DATA_DIR / f"python_{version}.jsonl"
    chunks = []

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            chunks.append(json.loads(line))

    print(f"Loaded {len(chunks)} chunks for Python {version}")
    return chunks


def index():
    """Index all Python versions."""
    print("Starting indexing...")

    # Initialize components
    embedding_model = EmbeddingModel()
    qdrant_store = QdrantStore()
    bm25_index = BM25Index()

    # Load all chunks
    all_chunks = []
    for version in settings.python_versions:
        chunks = load_chunks(version)
        all_chunks.extend(chunks)

    print(f"Total chunks to index: {len(all_chunks)}")

    # Generate embeddings
    print("Generating embeddings...")
    texts = [chunk["content"] for chunk in all_chunks]
    embeddings = embedding_model.embed(texts)
    print(f"Generated {len(embeddings)} embeddings")

    # Index in Qdrant
    print("Indexing in Qdrant...")
    qdrant_store.index_chunks(all_chunks, embeddings)
    print(f"Qdrant collection count: {qdrant_store.get_count()}")

    # Build BM25 index
    print("Building BM25 index...")
    bm25_index.build_index(all_chunks)

    # Save BM25 index and chunk lookup for later use
    import pickle

    with open(PROCESSED_DATA_DIR / "bm25_index.pkl", "wb") as f:
        pickle.dump(bm25_index, f)

    # Build chunk lookup
    chunk_lookup = {chunk["doc_id"]: chunk for chunk in all_chunks}
    with open(PROCESSED_DATA_DIR / "chunk_lookup.pkl", "wb") as f:
        pickle.dump(chunk_lookup, f)

    print("\n=== Indexing complete ===")


if __name__ == "__main__":
    index()
