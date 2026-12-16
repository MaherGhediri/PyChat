"""
Metadata generator for documentation chunks.

This module generates all required metadata fields for each chunk according
to the AGENT_BRIEF.md specification.
"""

import hashlib
import re
from datetime import datetime
from pathlib import Path
from typing import Literal


class MetadataGenerator:
    """Generate metadata for documentation chunks."""

    def __init__(self, version: Literal["3.9", "3.12"]):
        self.version = version

    def generate(
        self,
        chunk: dict,
        source_file: str,
        section_path: str,
    ) -> dict:
        """
        Generate metadata for a chunk.

        Args:
            chunk: Chunk dictionary with title, content, section_path, level
            source_file: Relative path to the source .rst file
            section_path: Full section path as string

        Returns:
            Chunk dictionary with all metadata fields
        """
        content = chunk["content"]

        # Generate stable IDs
        content_hash = self._hash_content(content)
        doc_id = self._generate_doc_id(source_file, section_path, content_hash)

        # Generate URL to official documentation
        url = self._generate_url(source_file, section_path)

        return {
            "doc_id": doc_id,
            "version": self.version,
            "source_file": source_file,
            "section_path": section_path,
            "title": chunk["title"],
            "url": url,
            "content": content,
            "content_hash": content_hash,
            "ingested_at": datetime.utcnow().isoformat(),
        }

    def _generate_doc_id(self, source_file: str, section_path: str, content_hash: str) -> str:
        """Generate a stable doc_id from version, file, section path, and content."""
        unique_string = f"{self.version}|{source_file}|{section_path}|{content_hash[:8]}"
        return hashlib.sha256(unique_string.encode()).hexdigest()[:16]

    def _hash_content(self, content: str) -> str:
        """Generate a hash of the chunk content for update detection."""
        return hashlib.sha256(content.encode()).hexdigest()

    def _generate_url(self, source_file: str, section_path: str) -> str:
        """
        Generate a URL to the official Python documentation.

        Args:
            source_file: Relative path like "library/tomllib.rst"
            section_path: Section path like "tomllib > Examples"

        Returns:
            URL to the official documentation page
        """
        # Convert .rst to .html
        html_file = source_file.replace(".rst", ".html")

        # Build base URL
        base_url = f"https://docs.python.org/{self.version}/{html_file}"

        # Add anchor for section (simplified - actual anchors may differ)
        # This is a best-effort approach; actual anchors may need manual mapping
        section_name = section_path.split(" > ")[-1].lower()
        section_name = re.sub(r"[^a-z0-9]+", "-", section_name).strip("-")
        anchor = f"#{section_name}" if section_name else ""

        return f"{base_url}{anchor}"
