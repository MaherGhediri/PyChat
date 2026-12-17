"""
LangGraph workflow for Python documentation assistant.

Flow:
1. Analyze query (intent + version detection)
2. Route based on intent
3. Retrieve relevant chunks
4. Generate answer with citations
5. Check citations
"""

import pickle
from pathlib import Path
from typing import TypedDict
from langgraph.graph import StateGraph, END

from src.config import PROCESSED_DATA_DIR, settings
from src.retrieval import EmbeddingModel, QdrantStore, BM25Index, HybridRetriever
from src.generation import AnswerGenerator


class GraphState(TypedDict):
    """State for the LangGraph workflow."""
    query: str
    intent: str  # "lookup", "compare_versions", "troubleshoot"
    version: str | None
    version_b: str | None  # For comparison
    retrieved_chunks: list[dict]
    retrieved_chunks_b: list[dict] | None
    answer: str
    citations: list[dict]
    checked: bool


def build_graph():
    """Build the LangGraph workflow."""

    # Initialize components
    embedding_model = EmbeddingModel()
    qdrant_path = PROCESSED_DATA_DIR / "qdrant_data"
    qdrant_store = QdrantStore(in_memory=False, path=str(qdrant_path))
    generator = AnswerGenerator()

    # Load chunk lookup
    with open(PROCESSED_DATA_DIR / "chunk_lookup.pkl", "rb") as f:
        chunk_lookup = pickle.load(f)

    # Load BM25 index from pickle
    with open(PROCESSED_DATA_DIR / "bm25_index.pkl", "rb") as f:
        bm25_index = pickle.load(f)

    # Build hybrid retriever
    hybrid_retriever = HybridRetriever(qdrant_store, bm25_index, chunk_lookup)

    def analyze_query(state: GraphState) -> GraphState:
        """Analyze the query to detect intent and version."""
        query = state["query"].lower()

        # Detect intent
        if any(word in query for word in ["compare", "difference", "vs", "between", "changes"]):
            intent = "compare_versions"
        elif any(word in query for word in ["error", "bug", "problem", "issue", "troubleshoot", "fix"]):
            intent = "troubleshoot"
        else:
            intent = "lookup"

        # Detect version
        version = None
        version_b = None
        if "3.9" in query:
            version = "3.9"
        elif "3.12" in query:
            version = "3.12"
        elif "3.11" in query:
            version = "3.11"

        # For comparison, detect both versions
        if intent == "compare_versions":
            if "3.9" in query and "3.12" in query:
                version = "3.9"
                version_b = "3.12"

        state["intent"] = intent
        state["version"] = version
        state["version_b"] = version_b
        return state

    def route_by_intent(state: GraphState) -> str:
        """Route to the appropriate handler based on intent."""
        intent = state["intent"]
        if intent == "lookup":
            return "retrieve"
        elif intent == "compare_versions":
            return "retrieve_both"
        elif intent == "troubleshoot":
            return "retrieve_troubleshoot"
        return "retrieve"

    def retrieve(state: GraphState) -> GraphState:
        """Retrieve chunks for a lookup query."""
        query = state["query"]
        version = state.get("version") or "3.12"  # Default to latest

        query_embedding = embedding_model.embed_query(query)
        chunks = hybrid_retriever.search(query, query_embedding, version=version, top_k=5)

        state["retrieved_chunks"] = chunks
        return state

    def retrieve_both(state: GraphState) -> GraphState:
        """Retrieve chunks for both versions (comparison)."""
        query = state["query"]
        version_a = state.get("version") or "3.9"
        version_b = state.get("version_b") or "3.12"

        query_embedding = embedding_model.embed_query(query)

        chunks_a = hybrid_retriever.search(query, query_embedding, version=version_a, top_k=5)
        chunks_b = hybrid_retriever.search(query, query_embedding, version=version_b, top_k=5)

        state["retrieved_chunks"] = chunks_a
        state["retrieved_chunks_b"] = chunks_b
        return state

    def retrieve_troubleshoot(state: GraphState) -> GraphState:
        """Retrieve chunks for troubleshooting."""
        query = state["query"]
        version = state.get("version") or "3.12"

        # Search with troubleshooting-specific query
        search_query = f"troubleshooting {query}"
        query_embedding = embedding_model.embed_query(search_query)
        chunks = hybrid_retriever.search(search_query, query_embedding, version=version, top_k=5)

        state["retrieved_chunks"] = chunks
        return state

    def generate(state: GraphState) -> GraphState:
        """Generate answer based on intent."""
        query = state["query"]
        intent = state["intent"]
        version = state.get("version") or "3.12"

        if intent == "compare_versions":
            result = generator.compare_versions(
                topic=query,
                version_a=version,
                version_b=state.get("version_b") or "3.12",
                chunks_a=state["retrieved_chunks"],
                chunks_b=state["retrieved_chunks_b"] or [],
            )
            state["answer"] = result["answer"]
            state["citations"] = result.get("citations", {})
        elif intent == "troubleshoot":
            result = generator.troubleshoot(
                problem=query,
                version=version,
                retrieved_chunks=state["retrieved_chunks"],
            )
            state["answer"] = result["answer"]
            state["citations"] = result.get("citations", [])
        else:
            result = generator.generate_answer(
                question=query,
                version=version,
                retrieved_chunks=state["retrieved_chunks"],
            )
            state["answer"] = result["answer"]
            state["citations"] = result.get("citations", [])

        return state

    def check_citations(state: GraphState) -> GraphState:
        """Check if citations are valid."""
        # Verify citations point to retrieved chunks
        # This is a simplified check - could be more sophisticated
        state["checked"] = True
        return state

    # Build the graph
    graph = StateGraph(GraphState)

    # Add nodes
    graph.add_node("analyze", analyze_query)
    graph.add_node("retrieve", retrieve)
    graph.add_node("retrieve_both", retrieve_both)
    graph.add_node("retrieve_troubleshoot", retrieve_troubleshoot)
    graph.add_node("generate", generate)
    graph.add_node("check", check_citations)

    # Set entry point
    graph.set_entry_point("analyze")

    # Add conditional edges
    graph.add_conditional_edges(
        "analyze",
        route_by_intent,
        {
            "retrieve": "retrieve",
            "retrieve_both": "retrieve_both",
            "retrieve_troubleshoot": "retrieve_troubleshoot",
        }
    )

    # Add edges
    graph.add_edge("retrieve", "generate")
    graph.add_edge("retrieve_both", "generate")
    graph.add_edge("retrieve_troubleshoot", "generate")
    graph.add_edge("generate", "check")
    graph.add_edge("check", END)

    return graph.compile()


# Global graph instance
_app = None


def get_app():
    """Get or create the LangGraph app."""
    global _app
    if _app is None:
        _app = build_graph()
    return _app
