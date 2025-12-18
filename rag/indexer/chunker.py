"""
Chapter Chunking Utility
Splits chapter content into overlapping chunks for RAG indexing.
"""

import re
from dataclasses import dataclass
from typing import Optional
from uuid import uuid4


@dataclass
class Chunk:
    """Represents a chunk of text from a chapter."""
    id: str
    chapter_id: str
    chapter_title: str
    chapter_slug: str
    text: str
    start_index: int
    end_index: int
    chunk_index: int
    token_count: int
    expertise_level: str


class ChapterChunker:
    """
    Splits chapter content into overlapping chunks.

    Uses token-based chunking with configurable size and overlap.
    Tokens are approximated by splitting on whitespace.
    """

    DEFAULT_CHUNK_SIZE = 350  # Target tokens per chunk (200-500 range)
    DEFAULT_OVERLAP = 50  # Overlap tokens between chunks
    MIN_CHUNK_SIZE = 100  # Minimum tokens for a valid chunk

    def __init__(
        self,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        overlap: int = DEFAULT_OVERLAP,
    ):
        """
        Initialize the chunker.

        Args:
            chunk_size: Target number of tokens per chunk
            overlap: Number of overlapping tokens between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap

    def _clean_content(self, content: str) -> str:
        """
        Clean MDX/markdown content for chunking.

        Removes:
        - HTML comments
        - Import statements
        - Export statements
        - Multiple newlines

        Args:
            content: Raw MDX content

        Returns:
            Cleaned text content
        """
        # Remove HTML comments
        content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)

        # Remove MDX import/export statements
        content = re.sub(r'^import\s+.*$', '', content, flags=re.MULTILINE)
        content = re.sub(r'^export\s+.*$', '', content, flags=re.MULTILINE)

        # Remove code blocks (keep for reference but simplify)
        # We keep code but mark it specially
        content = re.sub(r'```[\w]*\n', '\n[CODE]\n', content)
        content = re.sub(r'```', '\n[/CODE]\n', content)

        # Remove inline code backticks
        content = re.sub(r'`([^`]+)`', r'\1', content)

        # Remove markdown links but keep text
        content = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', content)

        # Remove image syntax
        content = re.sub(r'!\[([^\]]*)\]\([^)]+\)', r'[Image: \1]', content)

        # Normalize whitespace
        content = re.sub(r'\n{3,}', '\n\n', content)
        content = re.sub(r' +', ' ', content)

        return content.strip()

    def _tokenize(self, text: str) -> list[str]:
        """
        Simple whitespace tokenization.

        Args:
            text: Input text

        Returns:
            List of tokens
        """
        return text.split()

    def _count_tokens(self, text: str) -> int:
        """
        Count tokens in text.

        Args:
            text: Input text

        Returns:
            Token count
        """
        return len(self._tokenize(text))

    def chunk_text(
        self,
        text: str,
        chapter_id: str,
        chapter_title: str,
        chapter_slug: str,
        expertise_level: str = "beginner",
    ) -> list[Chunk]:
        """
        Split text into overlapping chunks.

        Args:
            text: Chapter content text
            chapter_id: UUID of the chapter
            chapter_title: Title of the chapter
            chapter_slug: URL slug of the chapter
            expertise_level: Content expertise level

        Returns:
            List of Chunk objects
        """
        # Clean the content
        cleaned_text = self._clean_content(text)

        # Tokenize
        tokens = self._tokenize(cleaned_text)

        if len(tokens) < self.MIN_CHUNK_SIZE:
            # If content is too small, return as single chunk
            return [
                Chunk(
                    id=str(uuid4()),
                    chapter_id=chapter_id,
                    chapter_title=chapter_title,
                    chapter_slug=chapter_slug,
                    text=cleaned_text,
                    start_index=0,
                    end_index=len(cleaned_text),
                    chunk_index=0,
                    token_count=len(tokens),
                    expertise_level=expertise_level,
                )
            ]

        chunks = []
        chunk_index = 0
        start_token_idx = 0

        while start_token_idx < len(tokens):
            # Calculate end token index
            end_token_idx = min(start_token_idx + self.chunk_size, len(tokens))

            # Get chunk tokens
            chunk_tokens = tokens[start_token_idx:end_token_idx]
            chunk_text = ' '.join(chunk_tokens)

            # Calculate character indices (approximate)
            start_char = sum(len(t) + 1 for t in tokens[:start_token_idx])
            end_char = start_char + len(chunk_text)

            # Only create chunk if it meets minimum size
            # (or if it's the last chunk)
            if len(chunk_tokens) >= self.MIN_CHUNK_SIZE or end_token_idx >= len(tokens):
                chunks.append(
                    Chunk(
                        id=str(uuid4()),
                        chapter_id=chapter_id,
                        chapter_title=chapter_title,
                        chapter_slug=chapter_slug,
                        text=chunk_text,
                        start_index=start_char,
                        end_index=end_char,
                        chunk_index=chunk_index,
                        token_count=len(chunk_tokens),
                        expertise_level=expertise_level,
                    )
                )
                chunk_index += 1

            # Move to next chunk with overlap
            start_token_idx = end_token_idx - self.overlap

            # Ensure we make progress
            if start_token_idx >= end_token_idx:
                break

        return chunks

    def chunk_chapter(
        self,
        chapter_id: str,
        chapter_title: str,
        chapter_slug: str,
        content_beginner: str,
        content_intermediate: str,
        content_expert: str,
    ) -> list[Chunk]:
        """
        Chunk all content variants of a chapter.

        Args:
            chapter_id: UUID of the chapter
            chapter_title: Title of the chapter
            chapter_slug: URL slug of the chapter
            content_beginner: Beginner-level content
            content_intermediate: Intermediate-level content
            content_expert: Expert-level content

        Returns:
            List of all chunks from all expertise levels
        """
        all_chunks = []

        # Chunk each expertise level
        for level, content in [
            ("beginner", content_beginner),
            ("intermediate", content_intermediate),
            ("expert", content_expert),
        ]:
            chunks = self.chunk_text(
                text=content,
                chapter_id=chapter_id,
                chapter_title=chapter_title,
                chapter_slug=chapter_slug,
                expertise_level=level,
            )
            all_chunks.extend(chunks)

        return all_chunks


# Global chunker instance
chunker = ChapterChunker()
