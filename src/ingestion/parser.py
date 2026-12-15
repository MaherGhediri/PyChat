"""
Parser for Python reStructuredText (.rst) documentation.

This module parses .rst files from the Python documentation and extracts
sections with their content using a simple regex-based approach.
"""

import re
from pathlib import Path
from typing import Generator


class RstParser:
    """Parser for reStructuredText files."""

    # RST section underlines (characters used for underlining)
    SECTION_CHARS = r"!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"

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
        sections = self._extract_sections(content)

        return {
            "file_path": str(file_path),
            "relative_path": self._get_relative_path(file_path),
            "sections": sections,
        }

    def _extract_sections(self, content: str) -> list[dict]:
        """
        Extract sections from RST content using header detection.

        RST sections are marked by:
        - A line of text followed by
        - A line of the same character repeated (===, ---, etc.)
        """
        sections = []

        # Pattern to match RST section headers
        # Matches: Title line followed by underline line of same chars
        section_pattern = re.compile(
            r"""
            ^([^\n]+)\n          # Title line (capture group 1)
            ([!\"#$%&'()*+,\-./:;<=>?@[\\\]^_`{|}~])\2+$  # Underline with same char (capture group 2)
            """,
            re.MULTILINE | re.VERBOSE,
        )

        # Find all section matches
        matches = list(section_pattern.finditer(content))

        if not matches:
            # No sections found, treat entire file as one section
            return [
                {
                    "title": Path(content.splitlines()[0] if content else "Untitled").name,
                    "content": content.strip(),
                    "level": 1,
                }
            ]

        # Extract sections based on matches
        for i, match in enumerate(matches):
            title = match.group(1).strip()
            underline_char = match.group(2)

            # Determine section level by position in RST convention
            # First unique char = level 1, second unique = level 2, etc.
            level = self._get_section_level(underline_char, matches[: i + 1])

            # Find content boundaries
            start = match.end()
            if i + 1 < len(matches):
                end = matches[i + 1].start()
            else:
                end = len(content)

            section_content = content[start:end].strip()

            if section_content:
                sections.append(
                    {
                        "title": title,
                        "content": section_content,
                        "level": level,
                    }
                )

        return sections

    def _get_section_level(self, char: str, previous_matches: list) -> int:
        """
        Determine section level based on RST convention.

        In RST, the first unique underline character is level 1,
        the second unique is level 2, etc.
        """
        # Collect unique underline chars seen so far
        seen_chars = set()
        for match in previous_matches:
            seen_chars.add(match.group(2))

        # Level is position in the set of unique chars
        unique_chars = sorted(seen_chars)
        return unique_chars.index(char) + 1

    def _get_relative_path(self, file_path: Path) -> str:
        """Get the path relative to the Doc/ directory."""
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
