"""
Parser for Python reStructuredText (.rst) documentation.

This module parses .rst files from the Python documentation and extracts
sections with their content.
"""

import re
from pathlib import Path
from typing import Generator

from docutils.core import publish_parts
from docutils.parsers.rst import Parser as RstParser
from docutils.utils import new_document
from docutils.frontend import OptionParser
from docutils.nodes import section, title, Text, paragraph, literal_block


class RstParser:
    """Parser for reStructuredText files."""

    def __init__(self):
        self.docutils_parser = RstParser()
        self.option_parser = OptionParser(components=(RstParser,))
        self.settings = self.option_parser.get_default_values()

    def parse_file(self, file_path: Path) -> dict:
        """
        Parse a single .rst file and extract sections.

        Args:
            file_path: Path to the .rst file

        Returns:
            Dictionary with file metadata and sections
        """
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        content = file_path.read_text(encoding="utf-8", errors="ignore")

        # Use docutils to parse the structure
        document = new_document(str(file_path), settings=self.settings)
        self.docutils_parser.parse(content, document)

        sections = self._extract_sections(document)

        return {
            "file_path": str(file_path),
            "relative_path": self._get_relative_path(file_path),
            "sections": sections,
        }

    def _extract_sections(self, document) -> list[dict]:
        """Extract sections from a docutils document tree."""
        sections = []

        for node in document.traverse():
            if isinstance(node, section):
                section_data = self._process_section(node)
                if section_data:
                    sections.append(section_data)

        return sections

    def _process_section(self, section_node) -> dict | None:
        """Process a single section node."""
        # Get section title
        title_node = section_node.first_child
        if not isinstance(title_node, title):
            return None

        title = title_node.astext().strip()

        # Get section content (everything after the title)
        content_parts = []
        for child in section_node.children:
            if isinstance(child, title):
                continue
            if isinstance(child, (paragraph, literal_block)):
                content_parts.append(child.astext())

        content = "\n\n".join(content_parts).strip()

        if not content:
            return None

        return {
            "title": title,
            "content": content,
            "level": self._get_section_level(section_node),
        }

    def _get_section_level(self, section_node) -> int:
        """Get the nesting level of a section."""
        level = 0
        parent = section_node.parent
        while parent:
            if isinstance(parent, section):
                level += 1
            parent = parent.parent
        return level

    def _get_relative_path(self, file_path: Path) -> str:
        """Get the path relative to the Doc/ directory."""
        # If path contains Doc/, return everything after it
        parts = file_path.parts
        try:
            doc_index = parts.index("Doc")
            return "/".join(parts[doc_index + 1 :])
        except ValueError:
            return str(file_path)

    def parse_directory(self, directory: Path) -> Generator[dict, None, None]:
        """
        Parse all .rst files in a directory recursively.

        Args:
            directory: Path to the directory containing .rst files

        Yields:
            Parsed file data dictionaries
        """
        for rst_file in directory.rglob("*.rst"):
            try:
                yield self.parse_file(rst_file)
            except Exception as e:
                print(f"Error parsing {rst_file}: {e}")
                continue
