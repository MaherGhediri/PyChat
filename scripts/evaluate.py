"""
Evaluation script for Python documentation assistant.

Computes:
- Recall@k for retrieval
- MRR (Mean Reciprocal Rank)
- Generation quality metrics
"""

import json
import pickle
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import PROCESSED_DATA_DIR, EVAL_RESULTS_DIR, settings
from src.retrieval import EmbeddingModel, QdrantStore, BM25Index, HybridRetriever
from src.generation import AnswerGenerator
from data.eval.questions import EVAL_QUESTIONS


def load_resources():
    """Load all resources for evaluation."""
    # Load BM25 index
    with open(PROCESSED_DATA_DIR / "bm25_index.pkl", "rb") as f:
        bm25_index = pickle.load(f)

    # Load chunk lookup
    with open(PROCESSED_DATA_DIR / "chunk_lookup.pkl", "rb") as f:
        chunk_lookup = pickle.load(f)

    # Initialize components
    embedding_model = EmbeddingModel()
    qdrant_path = PROCESSED_DATA_DIR / "qdrant_data"
    qdrant_store = QdrantStore(in_memory=False, path=str(qdrant_path))
    generator = AnswerGenerator()

    # Build hybrid retriever
    hybrid_retriever = HybridRetriever(qdrant_store, bm25_index, chunk_lookup)

    return {
        "embedding_model": embedding_model,
        "hybrid_retriever": hybrid_retriever,
        "generator": generator,
        "chunk_lookup": chunk_lookup,
    }


def compute_recall_at_k(retrieved_chunks: list[dict], expected_keywords: list[str], k: int = 5) -> float:
    """
    Compute Recall@k - whether expected keywords appear in top-k results.

    Args:
        retrieved_chunks: List of retrieved chunk dictionaries
        expected_keywords: List of keywords that should appear
        k: Number of top results to consider

    Returns:
        Recall score (0.0 to 1.0)
    """
    if not retrieved_chunks or not expected_keywords:
        return 0.0

    # Check top-k results
    top_k_chunks = retrieved_chunks[:k]
    found_keywords = set()

    for chunk in top_k_chunks:
        content = chunk.get("content", "").lower()
        title = chunk.get("title", "").lower()
        section = chunk.get("section_path", "").lower()

        for keyword in expected_keywords:
            if keyword.lower() in content or keyword.lower() in title or keyword.lower() in section:
                found_keywords.add(keyword.lower())

    return len(found_keywords) / len(expected_keywords)


def compute_mrr(retrieved_chunks: list[dict], expected_keywords: list[str]) -> float:
    """
    Compute Mean Reciprocal Rank.

    Args:
        retrieved_chunks: List of retrieved chunk dictionaries
        expected_keywords: List of keywords that should appear

    Returns:
        MRR score (0.0 to 1.0)
    """
    if not retrieved_chunks or not expected_keywords:
        return 0.0

    for rank, chunk in enumerate(retrieved_chunks, 1):
        content = chunk.get("content", "").lower()
        title = chunk.get("title", "").lower()
        section = chunk.get("section_path", "").lower()

        # Check if any expected keyword is found
        for keyword in expected_keywords:
            if keyword.lower() in content or keyword.lower() in title or keyword.lower() in section:
                return 1.0 / rank

    return 0.0


def compute_keyword_overlap(answer: str, expected_keywords: list[str]) -> float:
    """
    Compute keyword overlap between answer and expected keywords.

    Args:
        answer: Generated answer text
        expected_keywords: List of expected keywords

    Returns:
        Overlap score (0.0 to 1.0)
    """
    if not answer or not expected_keywords:
        return 0.0

    answer_lower = answer.lower()
    found_keywords = set()

    for keyword in expected_keywords:
        if keyword.lower() in answer_lower:
            found_keywords.add(keyword.lower())

    return len(found_keywords) / len(expected_keywords)


def evaluate_question(question: dict, resources: dict) -> dict:
    """Evaluate a single question."""
    query = question["question"]
    q_type = question["type"]
    version = question.get("version")
    expected_keywords = question.get("expected_keywords", [])

    # Get query embedding
    query_embedding = resources["embedding_model"].embed_query(query)

    results = {
        "id": question["id"],
        "type": q_type,
        "version": version,
        "question": query,
        "expected_keywords": expected_keywords,
    }

    if q_type == "lookup":
        # Retrieve for single version
        chunks = resources["hybrid_retriever"].search(
            query, query_embedding, version=version or "3.12", top_k=10
        )
        results["retrieved_chunks"] = chunks
        results["recall_at_5"] = compute_recall_at_k(chunks, expected_keywords, k=5)
        results["recall_at_10"] = compute_recall_at_k(chunks, expected_keywords, k=10)
        results["mrr"] = compute_mrr(chunks, expected_keywords)

        # Generate answer
        answer_result = resources["generator"].generate_answer(
            question=query,
            version=version or "3.12",
            retrieved_chunks=chunks[:5],
        )
        results["answer"] = answer_result["answer"]
        results["citations"] = answer_result.get("citations", [])
        results["keyword_overlap"] = compute_keyword_overlap(
            answer_result["answer"], expected_keywords
        )

    elif q_type == "compare":
        # Retrieve for both versions
        chunks_39 = resources["hybrid_retriever"].search(
            query, query_embedding, version="3.9", top_k=5
        )
        chunks_312 = resources["hybrid_retriever"].search(
            query, query_embedding, version="3.12", top_k=5
        )

        results["retrieved_chunks_39"] = chunks_39
        results["retrieved_chunks_312"] = chunks_312
        results["recall_at_5"] = (
            compute_recall_at_k(chunks_39, expected_keywords, k=5)
            + compute_recall_at_k(chunks_312, expected_keywords, k=5)
        ) / 2
        results["mrr"] = (
            compute_mrr(chunks_39, expected_keywords)
            + compute_mrr(chunks_312, expected_keywords)
        ) / 2

        # Generate comparison
        answer_result = resources["generator"].compare_versions(
            topic=query,
            version_a="3.9",
            version_b="3.12",
            chunks_a=chunks_39,
            chunks_b=chunks_312,
        )
        results["answer"] = answer_result["answer"]
        results["citations"] = answer_result.get("citations", {})
        results["keyword_overlap"] = compute_keyword_overlap(
            answer_result["answer"], expected_keywords
        )

    elif q_type == "troubleshoot":
        # Retrieve for troubleshooting
        search_query = f"troubleshooting {query}"
        chunks = resources["hybrid_retriever"].search(
            search_query, query_embedding, version=version or "3.12", top_k=10
        )
        results["retrieved_chunks"] = chunks
        results["recall_at_5"] = compute_recall_at_k(chunks, expected_keywords, k=5)
        results["recall_at_10"] = compute_recall_at_k(chunks, expected_keywords, k=10)
        results["mrr"] = compute_mrr(chunks, expected_keywords)

        # Generate troubleshooting answer
        answer_result = resources["generator"].troubleshoot(
            problem=query,
            version=version or "3.12",
            retrieved_chunks=chunks[:5],
        )
        results["answer"] = answer_result["answer"]
        results["citations"] = answer_result.get("citations", [])
        results["keyword_overlap"] = compute_keyword_overlap(
            answer_result["answer"], expected_keywords
        )

    return results


def compute_aggregate_metrics(results: list[dict]) -> dict:
    """Compute aggregate metrics across all questions."""
    total = len(results)

    # Retrieval metrics
    recall_at_5_values = [r.get("recall_at_5", 0) for r in results]
    recall_at_10_values = [r.get("recall_at_10", 0) for r in results]
    mrr_values = [r.get("mrr", 0) for r in results]

    # Generation metrics
    keyword_overlap_values = [r.get("keyword_overlap", 0) for r in results]

    # By type
    lookup_results = [r for r in results if r["type"] == "lookup"]
    compare_results = [r for r in results if r["type"] == "compare"]
    troubleshoot_results = [r for r in results if r["type"] == "troubleshoot"]

    metrics = {
        "total_questions": total,
        "by_type": {
            "lookup": len(lookup_results),
            "compare": len(compare_results),
            "troubleshoot": len(troubleshoot_results),
        },
        "retrieval": {
            "recall_at_5": sum(recall_at_5_values) / total,
            "recall_at_10": sum(recall_at_10_values) / total,
            "mrr": sum(mrr_values) / total,
        },
        "generation": {
            "keyword_overlap": sum(keyword_overlap_values) / total,
        },
        "by_type_metrics": {},
    }

    # Compute metrics by type
    for q_type, type_results in [
        ("lookup", lookup_results),
        ("compare", compare_results),
        ("troubleshoot", troubleshoot_results),
    ]:
        if type_results:
            metrics["by_type_metrics"][q_type] = {
                "count": len(type_results),
                "recall_at_5": sum(r.get("recall_at_5", 0) for r in type_results) / len(type_results),
                "mrr": sum(r.get("mrr", 0) for r in type_results) / len(type_results),
                "keyword_overlap": sum(r.get("keyword_overlap", 0) for r in type_results) / len(type_results),
            }

    return metrics


def save_results(results: list[dict], metrics: dict):
    """Save evaluation results to disk."""
    EVAL_RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Save detailed results
    with open(EVAL_RESULTS_DIR / "detailed_results.json", "w") as f:
        json.dump(results, f, indent=2)

    # Save aggregate metrics
    with open(EVAL_RESULTS_DIR / "metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    # Save summary report
    with open(EVAL_RESULTS_DIR / "summary.txt", "w") as f:
        f.write("Python Documentation Assistant - Evaluation Results\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Total Questions: {metrics['total_questions']}\n")
        f.write(f"By Type: {metrics['by_type']}\n\n")

        f.write("Retrieval Metrics:\n")
        f.write(f"  Recall@5: {metrics['retrieval']['recall_at_5']:.3f}\n")
        f.write(f"  Recall@10: {metrics['retrieval']['recall_at_10']:.3f}\n")
        f.write(f"  MRR: {metrics['retrieval']['mrr']:.3f}\n\n")

        f.write("Generation Metrics:\n")
        f.write(f"  Keyword Overlap: {metrics['generation']['keyword_overlap']:.3f}\n\n")

        f.write("By Type:\n")
        for q_type, type_metrics in metrics["by_type_metrics"].items():
            f.write(f"  {q_type}:\n")
            f.write(f"    Count: {type_metrics['count']}\n")
            f.write(f"    Recall@5: {type_metrics['recall_at_5']:.3f}\n")
            f.write(f"    MRR: {type_metrics['mrr']:.3f}\n")
            f.write(f"    Keyword Overlap: {type_metrics['keyword_overlap']:.3f}\n")
            f.write("\n")


def main():
    """Run evaluation."""
    print("=" * 60)
    print("Starting evaluation...")
    print(f"Questions: {len(EVAL_QUESTIONS)}")
    print("=" * 60)

    # Load resources
    print("\nLoading resources...")
    resources = load_resources()
    print("Resources loaded!")

    # Evaluate each question
    results = []
    for i, question in enumerate(EVAL_QUESTIONS, 1):
        print(f"\n[{i}/{len(EVAL_QUESTIONS)}] Evaluating: {question['question'][:50]}...")
        try:
            result = evaluate_question(question, resources)
            results.append(result)
            print(f"  [OK] Completed")
        except Exception as e:
            print(f"  [ERROR] {e}")
            results.append({
                "id": question["id"],
                "type": question["type"],
                "error": str(e),
            })

    # Compute aggregate metrics
    print("\n" + "=" * 60)
    print("Computing aggregate metrics...")
    metrics = compute_aggregate_metrics(results)

    # Save results
    print("Saving results...")
    save_results(results, metrics)

    # Print summary
    print("\n" + "=" * 60)
    print("=== EVALUATION COMPLETE ===")
    print("=" * 60)
    print(f"Total Questions: {metrics['total_questions']}")
    print(f"Recall@5: {metrics['retrieval']['recall_at_5']:.3f}")
    print(f"Recall@10: {metrics['retrieval']['recall_at_10']:.3f}")
    print(f"MRR: {metrics['retrieval']['mrr']:.3f}")
    print(f"Keyword Overlap: {metrics['generation']['keyword_overlap']:.3f}")
    print("\nResults saved to:", EVAL_RESULTS_DIR)


if __name__ == "__main__":
    main()
