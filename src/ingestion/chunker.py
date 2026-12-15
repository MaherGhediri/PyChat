"""
Section-based chunker for Python documentation.

This module chunks documentation sections based on structure (subsections)
rather than fixed character counts, keeping code blocks intact.
"""

import re
from typing import Generator

from src.config import settings


class SectionChunker:
    """Chunk documentation sections by structure."""

    def __init__(
        self,
        max_tokens: int | None = None,
        overlap_tokens: int | None = None,
    ):
        self.max_tokens = max_tokens or settings.chunk_size_tokens
        self.overlap_tokens = overlap_tokens or settings.chunk_overlap_tokens

    def chunk_section(self, section: dict, section_path: list[str]) -> Generator[dict, None, None]:
        """
        Chunk a section into smaller pieces.

        Args:
            section: Section dictionary with title and content
            section_path: List of parent section titles

        Yields:
            Chunk dictionaries with content and metadata
        """
        title = section["title"]
        content = section["content"]
        level = section["level"]

        # Update section path
        current_path = section_path + [title]

        # Estimate token count (rough approximation: 1 token ≈ 4 characters)
        estimated_tokens = len(content) // 4

        if estimated_tokens <= self.max_tokens:
            # Section is small enough, return as single chunk
            yield {
                "title": title,
                "content": content,
                "section_path": " > ".join(current_path),
                "level": level,
            }
        else:
            # Section is too large, split by paragraphs with overlap
            yield from self._split_by_paragraphs(
                title, content, current_path, level
            )

    def _split_by_paragraphs(
        self,
        title: str,
        content: str,
        section_path: list[str],
        level: int,
    ) -> Generator[dict, None, None]:
        """Split a large section by paragraphs with overlap."""
        # Split by double newlines (paragraphs)
        paragraphs = re.split(r"\n\n+", content)

        chunks = []
        current_chunk = []
        current_length = 0

        for para in paragraphs:
            para_tokens = len(para) // 4

            if current_length + para_tokens <= self.max_tokens:
                current_chunk.append(para)
                current_length += para_tokens
            else:
                if current_chunk:
                    chunks.append("\n\n".join(current_chunk))

                # Start new chunk with overlap
                overlap_chunks = self._get_overlap_chunks(current_chunk)
                current_chunk = overlap_chunks + [para]
                current_length = sum(len(p) // 4 for p in current_chunk)

        # Add remaining
        if current_chunk:
            chunks.append("\n\n".join(current_chunk))

        # Yield chunks
        for i, chunk_content in enumerate(chunks):
            yield {
                "title": f"{title} (part {i + 1})" if len(chunks) > 1 else title,
                "content": chunk_content,
                "section_path": " > ".join(section_path),
                "level": level,
            }

    def _get_overlap_chunks(self, paragraphs: list[str]) -> list[str]:
        """Get overlapping paragraphs from the end of the previous chunk."""
        if not paragraphs:
            return []

        overlap_count = 0
        overlap_length = 0

        # Count paragraphs from the end until we reach overlap_tokens
        for para in reversed(paragraphs):
            para_tokens = len(para) // 4
            if overlap_length + para_tokens <= self.overlap_tokens:
                overlap_length += para_tokens
                overlap_count += 1
            else:
                break

        return paragraphs[-overlap_count:] if overlap_count > 0 else []
