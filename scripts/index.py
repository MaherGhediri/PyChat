"""
Indexing script for Python documentation.

This script loads processed chunks, generates embeddings, and indexes them
into Qdrant and BM25 with progress tracking.

Embeddings are saved to disk for reuse - no need to re-compute.

Usage:
    python scripts/index.py [--limit N] [--batch-size N] [--reindex]
"""

import json
import sys
import argparse
import pickle
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
from tqdm import tqdm

from src.config import PROCESSED_DATA_DIR, settings
from src.retrieval import EmbeddingModel, QdrantStore, BM25Index


def load_chunks(version: str, limit: int | None = None) -> list[dict]:
    """Load chunks from JSONL file."""
    file_path = PROCESSED_DATA_DIR / f"python_{version}.jsonl"
    chunks = []

    with open(file_path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if limit and i >= limit:
                break
            chunks.append(json.loads(line))

    print(f"Loaded {len(chunks)} chunks for Python {version}")
    return chunks


def generate_embeddings_batch(
    model: EmbeddingModel,
    texts: list[str],
    batch_size: int = 100,
) -> np.ndarray:
    """Generate embeddings in batches with progress."""
    embeddings = []
    total_batches = (len(texts) + batch_size - 1) // batch_size

    for i in tqdm(range(0, len(texts), batch_size), desc="Generating embeddings", total=total_batches):
        batch = texts[i : i + batch_size]
        batch_embeddings = model.embed(batch)
        embeddings.extend(batch_embeddings)

    return np.array(embeddings)


def load_or_generate_embeddings(
    texts: list[str],
    embeddings_path: Path,
    batch_size: int = 100,
    force_regenerate: bool = False,
) -> np.ndarray:
    """Load embeddings from disk or generate them."""
    if embeddings_path.exists() and not force_regenerate:
        print(f"Loading embeddings from {embeddings_path}...")
        return np.load(embeddings_path)

    print("Generating embeddings (this will take a while)...")
    embedding_model = EmbeddingModel()
    embeddings = generate_embeddings_batch(embedding_model, texts, batch_size=batch_size)

    # Save embeddings to disk
    print(f"Saving embeddings to {embeddings_path}...")
    np.save(embeddings_path, embeddings)

    return embeddings


def index():
    """Index all Python versions."""
    parser = argparse.ArgumentParser(description="Index Python documentation")
    parser.add_argument("--limit", type=int, help="Limit chunks per version (for testing)")
    parser.add_argument("--batch-size", type=int, default=100, help="Batch size for embeddings")
    parser.add_argument("--reindex", action="store_true", help="Force re-indexing (ignore cached embeddings)")
    parser.add_argument("--docker", action="store_true", help="Use Docker Qdrant instance")
    args = parser.parse_args()

    print("=" * 60)
    print("Starting indexing...")
    print(f"Limit: {args.limit or 'None (all chunks)'}")
    print(f"Batch size: {args.batch_size}")
    print(f"Reindex: {args.reindex}")
    print("=" * 60)

    # Paths
    embeddings_path = PROCESSED_DATA_DIR / "embeddings.npy"
    bm25_index_path = PROCESSED_DATA_DIR / "bm25_index.pkl"
    chunk_lookup_path = PROCESSED_DATA_DIR / "chunk_lookup.pkl"
    qdrant_path = PROCESSED_DATA_DIR / "qdrant_data"

    # Load all chunks
    print("\n[1/4] Loading chunks...")
    all_chunks = []
    for version in settings.python_versions:
        chunks = load_chunks(version, limit=args.limit)
        all_chunks.extend(chunks)
    print(f"Total chunks to index: {len(all_chunks)}")

    # Load or generate embeddings
    print("\n[2/4] Loading/generating embeddings...")
    texts = [chunk["content"] for chunk in all_chunks]
    embeddings = load_or_generate_embeddings(
        texts, embeddings_path, batch_size=args.batch_size, force_regenerate=args.reindex
    )
    print(f"Embeddings shape: {embeddings.shape}")

    # Initialize Qdrant (Docker or local)
    print("\n[3/4] Indexing in Qdrant...")
    if args.docker:
        print("Using Docker Qdrant instance...")
        qdrant_store = QdrantStore(docker_mode=True)
    else:
        print("Using local Qdrant storage...")
        qdrant_store = QdrantStore(in_memory=False, path=str(qdrant_path))

    # Index in batches with unique IDs
    batch_size = 1000
    for i in tqdm(range(0, len(all_chunks), batch_size), desc="Indexing Qdrant", total=(len(all_chunks) + batch_size - 1) // batch_size):
        batch_chunks = all_chunks[i : i + batch_size]
        batch_embeddings = embeddings[i : i + batch_size].tolist()
        qdrant_store.index_chunks(batch_chunks, batch_embeddings, offset=i)

    print(f"Qdrant collection count: {qdrant_store.get_count()}")

    # Build BM25 index
    print("\n[4/4] Building BM25 index...")
    bm25_index = BM25Index()
    bm25_index.build_index(all_chunks)

    # Save indexes
    print("\nSaving indexes...")
    with open(bm25_index_path, "wb") as f:
        pickle.dump(bm25_index, f)

    chunk_lookup = {chunk["doc_id"]: chunk for chunk in all_chunks}
    with open(chunk_lookup_path, "wb") as f:
        pickle.dump(chunk_lookup, f)

    print("\n" + "=" * 60)
    print("=== Indexing complete ===")
    print(f"Indexed {len(all_chunks)} chunks")
    print(f"Embeddings saved to: {embeddings_path}")
    print(f"BM25 index saved to: {bm25_index_path}")
    print(f"Chunk lookup saved to: {chunk_lookup_path}")
    print(f"Qdrant data saved to: {qdrant_path}")
    print("=" * 60)
    print("\nFuture runs will load from disk - no re-indexing needed!")


if __name__ == "__main__":
    index()
