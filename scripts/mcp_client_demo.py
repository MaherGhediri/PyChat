"""
MCP client demo script.

This demonstrates how to use the MCP server tools.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.mcp_server.server import search_documentation, compare_versions, find_troubleshooting_steps


def demo_search():
    """Demo: Search documentation."""
    print("=" * 60)
    print("DEMO 1: Search Documentation")
    print("=" * 60)

    result = search_documentation(
        query="How do I parse a TOML file?",
        version="3.12",
        top_k=3,
    )

    print(f"Query: {result['query']}")
    print(f"Version: {result['version']}")
    print(f"Results: {result['count']}\n")

    for i, chunk in enumerate(result["results"], 1):
        print(f"[{i}] {chunk['title']}")
        print(f"    File: {chunk['source_file']}")
        print(f"    Section: {chunk['section_path']}")
        print(f"    Score: {chunk['score']:.4f}")
        print(f"    URL: {chunk['url']}\n")


def demo_compare():
    """Demo: Compare versions."""
    print("=" * 60)
    print("DEMO 2: Compare Versions")
    print("=" * 60)

    result = compare_versions(
        topic="pattern matching",
        version_a="3.9",
        version_b="3.12",
    )

    print(f"Topic: {result.get('topic', 'N/A')}")
    print(f"Versions: {result.get('versions', 'N/A')}\n")
    answer = result.get('answer', 'No answer generated')
    print("Comparison:")
    print(answer[:500] + "..." if len(answer) > 500 else answer)
    print()


def demo_troubleshoot():
    """Demo: Troubleshooting."""
    print("=" * 60)
    print("DEMO 3: Troubleshooting")
    print("=" * 60)

    result = find_troubleshooting_steps(
        error_or_problem="ModuleNotFoundError: No module named 'tomllib'",
        version="3.12",
    )

    print(f"Problem: {result.get('problem', 'N/A')}")
    print(f"Version: {result.get('version', 'N/A')}\n")
    answer = result.get('answer', 'No answer generated')
    print("Troubleshooting:")
    print(answer[:500] + "..." if len(answer) > 500 else answer)
    print()


def main():
    """Run all demos."""
    print("MCP Client Demo for Python Documentation Assistant\n")

    try:
        demo_search()
    except Exception as e:
        print(f"Search demo failed: {e}\n")

    try:
        demo_compare()
    except Exception as e:
        print(f"Compare demo failed: {e}\n")

    try:
        demo_troubleshoot()
    except Exception as e:
        print(f"Troubleshoot demo failed: {e}\n")

    print("=" * 60)
    print("Demo complete!")


if __name__ == "__main__":
    main()
