"""
Test script for Docker deployment.

Run this inside the Docker container to verify everything works.
"""

import sys
import os
sys.path.insert(0, '.')

from src.retrieval import QdrantStore, BM25Index, HybridRetriever, EmbeddingModel
from src.generation import AnswerGenerator
from src.config import PROCESSED_DATA_DIR
import pickle


def test_docker_setup():
    """Test if Docker setup is working correctly."""
    print("=" * 60)
    print("Testing Docker Setup for PyChat")
    print("=" * 60)
    
    # Check environment
    print(f"\nEnvironment:")
    print(f"  QDRANT_HOST: {os.getenv('QDRANT_HOST', 'not set')}")
    print(f"  QDRANT_PORT: {os.getenv('QDRANT_PORT', 'not set')}")
    print(f"  GOOGLE_API_KEY: {'set' if os.getenv('GOOGLE_API_KEY') else 'not set'}")
    
    # Test Qdrant connection
    print("\n[1/4] Testing Qdrant connection...")
    try:
        qdrant = QdrantStore(docker_mode=True)
        count = qdrant.get_count()
        print(f"  [OK] Connected to Qdrant")
        print(f"  [OK] Collection has {count} points")
    except Exception as e:
        print(f"  [ERROR] Qdrant connection failed: {e}")
        return False
    
    # Test BM25 index
    print("\n[2/4] Testing BM25 index...")
    try:
        with open(PROCESSED_DATA_DIR / "bm25_index.pkl", "rb") as f:
            bm25_index = pickle.load(f)
        print(f"  [OK] BM25 index loaded ({len(bm25_index.documents)} documents)")
    except Exception as e:
        print(f"  [ERROR] BM25 index failed: {e}")
        return False
    
    # Test chunk lookup
    print("\n[3/4] Testing chunk lookup...")
    try:
        with open(PROCESSED_DATA_DIR / "chunk_lookup.pkl", "rb") as f:
            chunk_lookup = pickle.load(f)
        print(f"  [OK] Chunk lookup loaded ({len(chunk_lookup)} chunks)")
    except Exception as e:
        print(f"  [ERROR] Chunk lookup failed: {e}")
        return False
    
    # Test embedding model
    print("\n[4/4] Testing embedding model...")
    try:
        embedding_model = EmbeddingModel()
        test_embedding = embedding_model.embed_query("test")
        print(f"  [OK] Embedding model loaded (dim: {len(test_embedding)})")
    except Exception as e:
        print(f"  [ERROR] Embedding model failed: {e}")
        return False
    
    # Test hybrid retriever
    print("\n[5/5] Testing hybrid retriever...")
    try:
        retriever = HybridRetriever(qdrant, bm25_index, chunk_lookup)
        query_embedding = embedding_model.embed_query("How do I parse TOML?")
        results = retriever.search("How do I parse TOML?", query_embedding, version="3.12", top_k=3)
        print(f"  [OK] Hybrid retriever working ({len(results)} results)")
        for i, r in enumerate(results[:2], 1):
            print(f"    [{i}] {r['title']}")
    except Exception as e:
        print(f"  [ERROR] Hybrid retriever failed: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("[SUCCESS] Docker setup is working correctly!")
    print("=" * 60)
    print("\nNext steps:")
    print("  1. Start Qdrant: docker-compose up -d qdrant")
    print("  2. Index data: python scripts/index.py --docker")
    print("  3. Run app: docker-compose up app")
    print("  4. Access: http://localhost:8501")
    
    return True


if __name__ == "__main__":
    success = test_docker_setup()
    sys.exit(0 if success else 1)
