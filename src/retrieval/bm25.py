"""
BM25 sparse retrieval index.
"""

from rank_bm25 import BM25Okapi
import nltk
from nltk.tokenize import word_tokenize

from src.config import settings


class BM25Index:
    """BM25 index for sparse retrieval."""

    def __init__(self):
        # Download NLTK data if needed
        try:
            nltk.data.find("tokenizers/punkt")
        except LookupError:
            nltk.download("punkt", quiet=True)

        self.index = None
        self.documents = []
        self.doc_ids = []

    def build_index(self, chunks: list[dict]):
        """
        Build BM25 index from chunks.

        Args:
            chunks: List of chunk dictionaries
        """
        self.documents = [chunk["content"] for chunk in chunks]
        self.doc_ids = [chunk["doc_id"] for chunk in chunks]

        # Tokenize documents
        tokenized_docs = [word_tokenize(doc.lower()) for doc in self.documents]

        # Build BM25 index
        self.index = BM25Okapi(tokenized_docs)
        print(f"Built BM25 index with {len(chunks)} documents")

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """
        Search for similar documents using BM25.

        Args:
            query: Query string
            top_k: Number of results to return

        Returns:
            List of chunk dictionaries with BM25 scores
        """
        if self.index is None:
            raise ValueError("BM25 index not built. Call build_index() first.")

        # Tokenize query
        tokenized_query = word_tokenize(query.lower())

        # Get BM25 scores
        scores = self.index.get_scores(tokenized_query)

        # Get top-k indices
        top_indices = scores.argsort()[-top_k:][::-1]

        return [
            {
                "score": float(scores[i]),
                "doc_id": self.doc_ids[i],
            }
            for i in top_indices
        ]
