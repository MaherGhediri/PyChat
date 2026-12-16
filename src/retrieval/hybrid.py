"""
Hybrid retrieval combining dense and BM25 with RRF.
"""

from typing import Any

from src.config import settings


class HybridRetriever:
    """Hybrid retriever using Reciprocal Rank Fusion (RRF)."""

    def __init__(self, dense_store, bm25_index, chunk_lookup: dict[str, dict]):
        """
        Initialize hybrid retriever.

        Args:
            dense_store: QdrantStore instance
            bm25_index: BM25Index instance
            chunk_lookup: Dictionary mapping doc_id to chunk data
        """
        self.dense_store = dense_store
        self.bm25_index = bm25_index
        self.chunk_lookup = chunk_lookup
        self.rrf_k = settings.rrf_k

    def search(
        self,
        query: str,
        query_embedding: list[float],
        version: str | None = None,
        top_k: int = 5,
    ) -> list[dict]:
        """
        Hybrid search using dense + BM25 with RRF.

        Args:
            query: Query string
            query_embedding: Query vector
            version: Filter by Python version
            top_k: Number of results to return

        Returns:
            List of chunk dictionaries with combined scores
        """
        # Get dense results
        dense_results = self.dense_store.search(query_embedding, version=version, top_k=top_k * 2)

        # Get BM25 results
        bm25_results = self.bm25_index.search(query, top_k=top_k * 2)

        # Combine using RRF
        combined_scores = {}

        # Add dense scores
        for rank, result in enumerate(dense_results):
            doc_id = result["doc_id"]
            rrf_score = 1.0 / (self.rrf_k + rank + 1)
            combined_scores[doc_id] = combined_scores.get(doc_id, 0) + rrf_score

        # Add BM25 scores
        for rank, result in enumerate(bm25_results):
            doc_id = result["doc_id"]
            rrf_score = 1.0 / (self.rrf_k + rank + 1)
            combined_scores[doc_id] = combined_scores.get(doc_id, 0) + rrf_score

        # Sort by combined score and get top-k
        sorted_doc_ids = sorted(combined_scores.keys(), key=lambda x: combined_scores[x], reverse=True)[:top_k]

        # Return full chunk data
        results = []
        for doc_id in sorted_doc_ids:
            chunk = self.chunk_lookup.get(doc_id)
            if chunk:
                results.append(
                    {
                        "score": combined_scores[doc_id],
                        "doc_id": doc_id,
                        "version": chunk["version"],
                        "source_file": chunk["source_file"],
                        "section_path": chunk["section_path"],
                        "title": chunk["title"],
                        "url": chunk["url"],
                        "content": chunk["content"],
                    }
                )

        return results
