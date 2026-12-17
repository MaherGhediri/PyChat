"""
Qdrant vector store for dense vector retrieval.
"""

from typing import Any
from pathlib import Path

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue

from src.config import settings


class QdrantStore:
    """Qdrant vector store for Python documentation."""

    def __init__(self, in_memory: bool = True, path: str | None = None, docker_mode: bool = False):
        """
        Initialize Qdrant store.

        Args:
            in_memory: If True, use in-memory mode (no persistence)
            path: Path for persistent storage (if in_memory=False)
            docker_mode: If True, connect to Docker Qdrant instance
        """
        if in_memory:
            self.client = QdrantClient(":memory:")
        elif docker_mode:
            # Connect to Docker Qdrant service
            self.client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
        elif path:
            # Persistent local storage
            self.client = QdrantClient(path=path)
        else:
            # Remote Qdrant server
            self.client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)

        self.collection_name = settings.qdrant_collection_name
        self._ensure_collection()

    def _ensure_collection(self):
        """Ensure the collection exists."""
        collections = self.client.get_collections().collections
        collection_names = [c.name for c in collections]

        if self.collection_name not in collection_names:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE),  # bge-small-en-v1.5 is 384 dim
            )
            print(f"Created collection: {self.collection_name}")

    def index_chunks(self, chunks: list[dict], embeddings: list[list[float]], offset: int = 0):
        """
        Index chunks with their embeddings.

        Args:
            chunks: List of chunk dictionaries with metadata
            embeddings: List of embedding vectors
            offset: Starting ID offset for this batch
        """
        points = []
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            point = PointStruct(
                id=offset + i,  # Unique ID across all batches
                vector=embedding,
                payload={
                    "doc_id": chunk["doc_id"],
                    "version": chunk["version"],
                    "source_file": chunk["source_file"],
                    "section_path": chunk["section_path"],
                    "title": chunk["title"],
                    "url": chunk["url"],
                    "content": chunk["content"],
                    "content_hash": chunk["content_hash"],
                },
            )
            points.append(point)

        self.client.upsert(collection_name=self.collection_name, points=points)
        print(f"Indexed {len(points)} chunks in Qdrant (offset {offset})")

    def search(
        self,
        query_embedding: list[float],
        version: str | None = None,
        top_k: int = 5,
    ) -> list[dict]:
        """
        Search for similar chunks.

        Args:
            query_embedding: Query vector
            version: Filter by Python version (e.g., "3.9", "3.12")
            top_k: Number of results to return

        Returns:
            List of chunk dictionaries with scores
        """
        # Build filter if version is specified
        query_filter = None
        if version:
            query_filter = Filter(
                must=[
                    FieldCondition(
                        key="version",
                        match=MatchValue(value=version),
                    )
                ]
            )

        # Use query_points for newer qdrant-client versions
        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_embedding,
            query_filter=query_filter,
            limit=top_k,
        ).points

        return [
            {
                "score": result.score,
                "doc_id": result.payload["doc_id"],
                "version": result.payload["version"],
                "source_file": result.payload["source_file"],
                "section_path": result.payload["section_path"],
                "title": result.payload["title"],
                "url": result.payload["url"],
                "content": result.payload["content"],
            }
            for result in results
        ]

    def get_count(self) -> int:
        """Get total number of indexed chunks."""
        return self.client.count(collection_name=self.collection_name).count
