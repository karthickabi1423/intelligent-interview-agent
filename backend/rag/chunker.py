"""
Text Chunker — Splits documents into overlapping chunks for RAG storage.

Strategy: character-based sliding window with configurable size and overlap.
This is simple, dependency-free, and easy to explain in an interview.
"""

import logging
from typing import List

from config import settings

logger = logging.getLogger(__name__)


def chunk_text(
    text: str,
    chunk_size: int = None,
    overlap: int = None,
) -> List[str]:
    """
    Split text into overlapping character-based chunks.

    Args:
        text:       The input text to chunk.
        chunk_size: Max characters per chunk (defaults to settings.chunk_size).
        overlap:    Overlap characters between consecutive chunks
                    (defaults to settings.chunk_overlap).

    Returns:
        List of text chunk strings.

    Interview Talking Point:
        "We use a sliding window approach — each chunk overlaps with the
        previous one so that context at chunk boundaries is not lost."
    """
    if chunk_size is None:
        chunk_size = settings.chunk_size
    if overlap is None:
        overlap = settings.chunk_overlap

    text = text.strip()
    if not text:
        return []

    chunks: List[str] = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        # Move forward by (chunk_size - overlap) to create the sliding window
        start += chunk_size - overlap

    logger.info(
        "[Chunker] Created %d chunks from %d chars (size=%d, overlap=%d)",
        len(chunks),
        len(text),
        chunk_size,
        overlap,
    )
    return chunks
