"""Streamlit web interface for the Python documentation assistant."""

import streamlit as st
import pickle
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.config import PROCESSED_DATA_DIR, settings
from src.retrieval import EmbeddingModel, QdrantStore, BM25Index, HybridRetriever
from src.generation import AnswerGenerator

st.set_page_config(page_title="Python Docs Assistant", page_icon="🐍")


def load_resources():
    """Load resources once per session."""
    if "resources" not in st.session_state:
        # Load BM25 index
        with open(PROCESSED_DATA_DIR / "bm25_index.pkl", "rb") as f:
            bm25_index = pickle.load(f)

        # Load chunk lookup
        with open(PROCESSED_DATA_DIR / "chunk_lookup.pkl", "rb") as f:
            chunk_lookup = pickle.load(f)

        # Initialize components
        embedding_model = EmbeddingModel()
        
        # Check if running in Docker (QDRANT_HOST env var set to 'qdrant')
        import os
        docker_mode = os.getenv('QDRANT_HOST') == 'qdrant'
        
        if docker_mode:
            qdrant_store = QdrantStore(docker_mode=True)
        else:
            qdrant_path = PROCESSED_DATA_DIR / "qdrant_data"
            qdrant_store = QdrantStore(in_memory=False, path=str(qdrant_path))
        
        generator = AnswerGenerator()

        # Build hybrid retriever
        hybrid_retriever = HybridRetriever(qdrant_store, bm25_index, chunk_lookup)

        st.session_state["resources"] = {
            "embedding_model": embedding_model,
            "qdrant_store": qdrant_store,
            "bm25_index": bm25_index,
            "chunk_lookup": chunk_lookup,
            "hybrid_retriever": hybrid_retriever,
            "generator": generator,
        }

    return st.session_state["resources"]


def main():
    st.title("🐍 Python Documentation Assistant")
    st.markdown("Ask questions about Python 3.9 and 3.12 documentation")

    # Sidebar
    with st.sidebar:
        st.header("Settings")
        version = st.selectbox("Python Version", ["3.9", "3.12", "Compare Both"])
        top_k = st.slider("Number of chunks", 1, 10, 5)

    # Chat interface
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "citations" in message:
                with st.expander("Citations"):
                    for citation in message["citations"]:
                        st.markdown(f"- **{citation['title']}**")
                        st.markdown(f"  - File: `{citation['source_file']}`")
                        st.markdown(f"  - Section: {citation['section_path']}")
                        st.markdown(f"  - [Link]({citation['url']})")

    # User input
    if prompt := st.chat_input("Ask a question about Python..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Searching documentation..."):
                resources = load_resources()

                try:
                    # Generate query embedding
                    query_embedding = resources["embedding_model"].embed_query(prompt)

                    if version == "Compare Both":
                        # Search both versions
                        chunks_39 = resources["hybrid_retriever"].search(
                            prompt, query_embedding, version="3.9", top_k=top_k
                        )
                        chunks_312 = resources["hybrid_retriever"].search(
                            prompt, query_embedding, version="3.12", top_k=top_k
                        )

                        # Generate comparison
                        result = resources["generator"].compare_versions(
                            topic=prompt,
                            version_a="3.9",
                            version_b="3.12",
                            chunks_a=chunks_39,
                            chunks_b=chunks_312,
                        )

                        answer = result["answer"]
                        citations = result.get("citations", [])

                    else:
                        # Search single version
                        chunks = resources["hybrid_retriever"].search(
                            prompt, query_embedding, version=version, top_k=top_k
                        )

                        # Generate answer
                        result = resources["generator"].generate_answer(
                            question=prompt,
                            version=version,
                            retrieved_chunks=chunks,
                        )

                        answer = result["answer"]
                        citations = result.get("citations", [])

                    # Display answer
                    st.markdown(answer)

                    # Store in chat history
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "citations": citations if isinstance(citations, list) else [],
                        }
                    )

                    # Show retrieved chunks
                    with st.expander("Retrieved chunks"):
                        if version == "Compare Both":
                            st.subheader("Python 3.9")
                            for chunk in chunks_39:
                                st.markdown(f"**{chunk['title']}** - {chunk['section_path']}")
                                st.markdown(f"Score: {chunk['score']:.4f}")
                                st.markdown(f"[Link]({chunk['url']})")
                                st.divider()

                            st.subheader("Python 3.12")
                            for chunk in chunks_312:
                                st.markdown(f"**{chunk['title']}** - {chunk['section_path']}")
                                st.markdown(f"Score: {chunk['score']:.4f}")
                                st.markdown(f"[Link]({chunk['url']})")
                                st.divider()
                        else:
                            for chunk in chunks:
                                st.markdown(f"**{chunk['title']}** - {chunk['section_path']}")
                                st.markdown(f"Score: {chunk['score']:.4f}")
                                st.markdown(f"[Link]({chunk['url']})")
                                st.divider()

                except Exception as e:
                    st.error(f"Error: {e}")
                    st.session_state.messages.append(
                        {"role": "assistant", "content": f"Error: {e}"}
                    )


if __name__ == "__main__":
    main()
