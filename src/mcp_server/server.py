"""
MCP server exposing Python documentation tools.

Tools:
1. search_documentation - Search for documentation chunks
2. compare_versions - Compare documentation between Python versions
3. find_troubleshooting_steps - Find troubleshooting steps
"""

import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fastmcp import FastMCP

from src.config import PROCESSED_DATA_DIR, settings
from src.retrieval import EmbeddingModel, QdrantStore, BM25Index, HybridRetriever
from src.generation import AnswerGenerator

# Initialize FastMCP server
mcp = FastMCP("python-docs-assistant")

# Global state for loaded resources
_state = {
    "embedding_model": None,
    "qdrant_store": None,
    "bm25_index": None,
    "chunk_lookup": None,
    "hybrid_retriever": None,
    "generator": None,
}


def _load_resources():
    """Load all required resources lazily."""
    if _state["hybrid_retriever"] is None:
        # Load BM25 index
        with open(PROCESSED_DATA_DIR / "bm25_index.pkl", "rb") as f:
            _state["bm25_index"] = pickle.load(f)

        # Load chunk lookup
        with open(PROCESSED_DATA_DIR / "chunk_lookup.pkl", "rb") as f:
            _state["chunk_lookup"] = pickle.load(f)

        # Initialize embedding model
        _state["embedding_model"] = EmbeddingModel()

        # Initialize Qdrant store with persistent storage
        qdrant_path = PROCESSED_DATA_DIR / "qdrant_data"
        _state["qdrant_store"] = QdrantStore(in_memory=False, path=str(qdrant_path))

        # Load indexed data from Qdrant
        # Note: In-memory Qdrant won't persist between restarts
        # For production, use persistent Qdrant

        # Initialize hybrid retriever
        _state["hybrid_retriever"] = HybridRetriever(
            _state["qdrant_store"],
            _state["bm25_index"],
            _state["chunk_lookup"],
        )

        # Initialize generator
        _state["generator"] = AnswerGenerator()

    return _state


def _validate_version(version: str) -> str:
    """Validate Python version."""
    valid_versions = ["3.9", "3.12"]
    if version not in valid_versions:
        raise ValueError(f"Invalid version '{version}'. Must be one of: {', '.join(valid_versions)}")
    return version


@mcp.tool()
def search_documentation(query: str, version: str, top_k: int = 5) -> dict:
    """
    Search Python documentation for relevant chunks.

    Args:
        query: The search query
        version: Python version ("3.9" or "3.12")
        top_k: Number of results to return (default 5)

    Returns:
        Dictionary with retrieved chunks and scores
    """
    version = _validate_version(version)
    state = _load_resources()

    # Generate query embedding
    query_embedding = state["embedding_model"].embed_query(query)

    # Hybrid search
    results = state["hybrid_retriever"].search(
        query=query,
        query_embedding=query_embedding,
        version=version,
        top_k=top_k,
    )

    return {
        "query": query,
        "version": version,
        "results": results,
        "count": len(results),
    }


@mcp.tool()
def compare_versions(topic: str, version_a: str = "3.9", version_b: str = "3.12") -> dict:
    """
    Compare documentation between two Python versions.

    Args:
        topic: The topic to compare
        version_a: First Python version (default "3.9")
        version_b: Second Python version (default "3.12")

    Returns:
        Dictionary with comparison and citations
    """
    version_a = _validate_version(version_a)
    version_b = _validate_version(version_b)
    state = _load_resources()

    # Search for both versions
    query_embedding = state["embedding_model"].embed_query(topic)

    chunks_a = state["hybrid_retriever"].search(
        query=topic,
        query_embedding=query_embedding,
        version=version_a,
        top_k=5,
    )

    chunks_b = state["hybrid_retriever"].search(
        query=topic,
        query_embedding=query_embedding,
        version=version_b,
        top_k=5,
    )

    try:
        # Generate comparison
        comparison = state["generator"].compare_versions(
            topic=topic,
            version_a=version_a,
            version_b=version_b,
            chunks_a=chunks_a,
            chunks_b=chunks_b,
        )
        return comparison
    except Exception as e:
        # Return error info instead of crashing
        return {
            "error": str(e),
            "topic": topic,
            "versions": [version_a, version_b],
            "answer": f"Error generating comparison: {e}",
            "citations": {version_a: [], version_b: []},
        }


@mcp.tool()
def find_troubleshooting_steps(error_or_problem: str, version: str) -> dict:
    """
    Find troubleshooting steps for a Python problem.

    Args:
        error_or_problem: Description of the error or problem
        version: Python version ("3.9" or "3.12")

    Returns:
        Dictionary with troubleshooting steps and citations
    """
    version = _validate_version(version)
    state = _load_resources()

    # Search for relevant documentation
    query_embedding = state["embedding_model"].embed_query(error_or_problem)

    results = state["hybrid_retriever"].search(
        query=error_or_problem,
        query_embedding=query_embedding,
        version=version,
        top_k=5,
    )

    # Generate troubleshooting steps
    troubleshooting = state["generator"].troubleshoot(
        problem=error_or_problem,
        version=version,
        retrieved_chunks=results,
    )

    return troubleshooting


def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
