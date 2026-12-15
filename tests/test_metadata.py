"""
Tests for the MetadataGenerator.
"""

import pytest

from src.ingestion.metadata import MetadataGenerator


def test_metadata_fields():
    """Test that all required metadata fields are present."""
    gen = MetadataGenerator("3.12")

    chunk = {
        "title": "Test Section",
        "content": "Test content.",
        "section_path": "module > Test Section",
        "level": 1,
    }

    metadata = gen.generate(chunk, "library/test.rst", "module > Test Section")

    # Check all required fields
    assert "doc_id" in metadata
    assert "version" in metadata
    assert "source_file" in metadata
    assert "section_path" in metadata
    assert "title" in metadata
    assert "url" in metadata
    assert "content" in metadata
    assert "content_hash" in metadata
    assert "ingested_at" in metadata


def test_version():
    """Test that version is correctly set."""
    gen = MetadataGenerator("3.9")

    chunk = {
        "title": "Test",
        "content": "Content",
        "section_path": "Test",
        "level": 1,
    }

    metadata = gen.generate(chunk, "test.rst", "Test")

    assert metadata["version"] == "3.9"


def test_doc_id_stability():
    """Test that doc_id is stable for the same input."""
    gen = MetadataGenerator("3.12")

    chunk = {
        "title": "Test",
        "content": "Content",
        "section_path": "Test",
        "level": 1,
    }

    metadata1 = gen.generate(chunk, "test.rst", "Test")
    metadata2 = gen.generate(chunk, "test.rst", "Test")

    assert metadata1["doc_id"] == metadata2["doc_id"]


def test_content_hash():
    """Test that content_hash changes when content changes."""
    gen = MetadataGenerator("3.12")

    chunk1 = {
        "title": "Test",
        "content": "Original content",
        "section_path": "Test",
        "level": 1,
    }

    chunk2 = {
        "title": "Test",
        "content": "Modified content",
        "section_path": "Test",
        "level": 1,
    }

    metadata1 = gen.generate(chunk1, "test.rst", "Test")
    metadata2 = gen.generate(chunk2, "test.rst", "Test")

    assert metadata1["content_hash"] != metadata2["content_hash"]


def test_url_generation():
    """Test that URL is generated correctly."""
    gen = MetadataGenerator("3.12")

    chunk = {
        "title": "Examples",
        "content": "Content",
        "section_path": "tomllib > Examples",
        "level": 1,
    }

    metadata = gen.generate(chunk, "library/tomllib.rst", "tomllib > Examples")

    assert "docs.python.org/3.12" in metadata["url"]
    assert "library/tomllib.html" in metadata["url"]
