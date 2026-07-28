"""
Resume Parser Service — Extracts plain text from PDF and DOCX files.
"""

import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


def parse_resume(file_path: str) -> str:
    """
    Extract raw text from a resume file.

    Supports:
        - PDF  (via PyMuPDF)
        - DOCX (via python-docx)

    Args:
        file_path: Absolute path to the uploaded resume file.

    Returns:
        Extracted text as a single string.

    Raises:
        ValueError: If the file extension is not supported.
        RuntimeError: If parsing fails.
    """
    logger.info("[Resume Parser] Parsing file: %s", file_path)

    ext = Path(file_path).suffix.lower()

    if ext == ".pdf":
        return _parse_pdf(file_path)
    elif ext in (".docx", ".doc"):
        return _parse_docx(file_path)
    else:
        raise ValueError(f"[Resume Parser] Unsupported file type: {ext}. Use PDF or DOCX.")


def _parse_pdf(file_path: str) -> str:
    """Extract text from a PDF using PyMuPDF (fitz)."""
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(file_path)
        pages_text = []

        for page_num, page in enumerate(doc, start=1):
            page_text = page.get_text("text")
            if page_text.strip():
                pages_text.append(page_text)
            logger.debug("[Resume Parser] PDF page %d extracted.", page_num)

        doc.close()
        full_text = "\n".join(pages_text)
        logger.info(
            "[Resume Parser] PDF parsed successfully. Characters extracted: %d",
            len(full_text),
        )
        return full_text

    except Exception as e:
        raise RuntimeError(f"[Resume Parser] PDF parsing failed: {e}") from e


def _parse_docx(file_path: str) -> str:
    """Extract text from a DOCX using python-docx."""
    try:
        from docx import Document

        doc = Document(file_path)
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
        full_text = "\n".join(paragraphs)

        logger.info(
            "[Resume Parser] DOCX parsed successfully. Characters extracted: %d",
            len(full_text),
        )
        return full_text

    except Exception as e:
        raise RuntimeError(f"[Resume Parser] DOCX parsing failed: {e}") from e
