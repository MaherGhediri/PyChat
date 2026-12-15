"""
Tests for the SectionChunker.
"""

import pytest

from src.ingestion.chunker import SectionChunker


def test_small_section():
    """Test that a small section is returned as a single chunk."""
    chunker = SectionChunker(max_tokens=100)

    section = {
        "title": "Introduction",
        "content": "This is a short section.",
        "level": 1,
    }

    chunks = list(chunker.chunk_section(section, []))

    assert len(chunks) == 1
    assert chunks[0]["title"] == "Introduction"
    assert chunks[0]["content"] == "This is a short section."
    assert chunks[0]["section_path"] == "Introduction"


def test_large_section_split():
    """Test that a large section is split into multiple chunks."""
    chunker = SectionChunker(max_tokens=50, overlap_tokens=10)

    # Create a large section (roughly 200 characters = ~50 tokens)
    large_content = "\n\n".join(["Paragraph " + str(i) * 20 for i in range(10)])

    section = {
        "title": "Large Section",
        "content": large_content,
        "level": 1,
    }

    chunks = list(chunker.chunk_section(section, []))

    assert len(chunks) > 1
    # Check that chunks have proper titles
    assert all("Large Section" in chunk["title"] for chunk in chunks)


def test_section_path():
    """Test that section path is properly constructed."""
    chunker = SectionChunker()

    section = {
        "title": "Examples",
        "content": "Example content.",
        "level": 2,
    }

    chunks = list(chunker.chunk_section(section, ["tomllib"]))

    assert chunks[0]["section_path"] == "tomllib > Examples"
