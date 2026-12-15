"""
Ingestion script for Python documentation.

This script downloads, parses, chunks, and saves Python documentation
with metadata as JSONL files.

Usage:
    python scripts/ingest.py
"""

import json
import sys
from pathlib import Path

# Add parent directory to path so src can be imported
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import PROCESSED_DATA_DIR, RAW_DATA_DIR, settings
from src.ingestion import RstParser, SectionChunker, MetadataGenerator


def ingest_version(version: str) -> Path:
    """
    Ingest documentation for a specific Python version.

    Args:
        version: Python version ("3.9" or "3.12")

    Returns:
        Path to the output JSONL file
    """
    print(f"\n=== Ingesting Python {version} ===")

    # Paths
    doc_dir = RAW_DATA_DIR / f"cpython-{version}" / "Doc"
    output_file = PROCESSED_DATA_DIR / f"python_{version}.jsonl"

    if not doc_dir.exists():
        print(f"ERROR: Documentation directory not found: {doc_dir}")
        print("Run 'python scripts/download_docs.py' first.")
        raise FileNotFoundError(f"Documentation not found: {doc_dir}")

    # Initialize components
    parser = RstParser()
    chunker = SectionChunker()
    metadata_gen = MetadataGenerator(version)

    # Parse files
    print(f"Parsing .rst files from {doc_dir}...")
    parsed_files = list(parser.parse_directory(doc_dir))
    print(f"Found {len(parsed_files)} .rst files")

    # Process into chunks
    print("Chunking and generating metadata...")
    chunks = []

    for file_data in parsed_files:
        source_file = file_data["relative_path"]

        for section in file_data["sections"]:
            # Recursively chunk sections (handle subsections)
            for chunk in chunker.chunk_section(section, []):
                # Generate full section path
                section_path = chunk["section_path"]

                # Add metadata
                chunk_with_metadata = metadata_gen.generate(
                    chunk, source_file, section_path
                )
                chunks.append(chunk_with_metadata)

    print(f"Generated {len(chunks)} chunks")

    # Save as JSONL
    print(f"Saving to {output_file}...")
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print(f"Done! Saved {len(chunks)} chunks to {output_file}")

    return output_file


def main():
    """Ingest all configured Python versions."""
    print("Starting Python documentation ingestion...")

    for version in settings.python_versions:
        try:
            ingest_version(version)
        except Exception as e:
            print(f"ERROR ingesting {version}: {e}")
            continue

    print("\n=== Ingestion complete ===")


if __name__ == "__main__":
    main()
