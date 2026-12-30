"""Layout-aware PDF text extraction for Job Descriptions (PyMuPDF).

Lives as a module inside the Python Engine (not a separate microservice).
Pure Python — zero FastAPI, Redis, or R2 dependencies.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import pymupdf
from pydantic import BaseModel, Field

DEFAULT_MAX_PAGES = 10
DEFAULT_MAX_BYTES = 5 * 1024 * 1024  # 5 MB
SCANNED_CHAR_THRESHOLD = 100


class PDFParseError(Exception):
    """Typed failure raised when a PDF cannot be safely extracted."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class PDFExtractResult(BaseModel):
    """Structured result returned for both sync preview and async pipeline."""

    text: str
    page_count: int = Field(ge=0)
    char_count: int = Field(ge=0)
    is_scanned_warning: bool = False
    warnings: list[str] = Field(default_factory=list)


def _strip_repeated_edges(page_lines: list[list[str]]) -> list[list[str]]:
    """Remove repeated header/footer lines appearing on most pages (>= 3 pages)."""
    if len(page_lines) < 3:
        return page_lines

    first_lines = Counter(lines[0].strip() for lines in page_lines if lines)
    last_lines = Counter(lines[-1].strip() for lines in page_lines if lines)
    threshold = max(2, len(page_lines) - 1)

    repeated_headers = {line for line, cnt in first_lines.items() if line and cnt >= threshold}
    repeated_footers = {line for line, cnt in last_lines.items() if line and cnt >= threshold}

    cleaned: list[list[str]] = []
    for lines in page_lines:
        start = 1 if lines and lines[0].strip() in repeated_headers else 0
        end = len(lines) - 1 if lines and lines[-1].strip() in repeated_footers else len(lines)
        cleaned.append(lines[start:end] if end > start else lines)
    return cleaned


def extract_pdf_text(
    source: bytes | str | Path,
    *,
    max_pages: int = DEFAULT_MAX_PAGES,
    max_bytes: int = DEFAULT_MAX_BYTES,
) -> PDFExtractResult:
    """Extract clean reading-order text from a JD PDF.

    Args:
        source: Raw PDF bytes or local file path.
        max_pages: Maximum allowed page count (guards against giant uploads).
        max_bytes: Maximum allowed raw PDF byte size.
    """
    if isinstance(source, (str, Path)):
        path = Path(source)
        if not path.is_file():
            raise PDFParseError("PDF_NOT_FOUND", f"PDF file not found: {path}")
        raw_bytes = path.read_bytes()
    else:
        raw_bytes = source

    if len(raw_bytes) == 0:
        raise PDFParseError("PDF_EMPTY", "Uploaded PDF file is empty.")
    if len(raw_bytes) > max_bytes:
        max_mb = max_bytes / (1024 * 1024)
        raise PDFParseError(
            "PDF_TOO_LARGE",
            f"PDF exceeds maximum allowed size of {max_mb:.1f} MB.",
        )

    try:
        doc = pymupdf.open(stream=raw_bytes, filetype="pdf")
    except Exception as exc:
        raise PDFParseError("PDF_CORRUPT", "Could not open PDF — file may be corrupt.") from exc

    with doc:
        if doc.needs_pass:
            raise PDFParseError(
                "PDF_ENCRYPTED",
                "PDF is password-protected. Please unlock it or paste the text directly.",
            )

        page_count = doc.page_count
        if page_count == 0:
            raise PDFParseError("PDF_EMPTY", "PDF contains zero pages.")
        if page_count > max_pages:
            raise PDFParseError(
                "PDF_TOO_MANY_PAGES",
                f"PDF has {page_count} pages (limit is {max_pages} for job descriptions).",
            )

        # sort=True preserves visual reading order across multi-column layouts.
        page_lines: list[list[str]] = []
        for page in doc:
            raw_text = page.get_text("text", sort=True)
            lines = [line.rstrip() for line in raw_text.splitlines() if line.strip()]
            page_lines.append(lines)

    cleaned_pages = _strip_repeated_edges(page_lines)
    merged_text = "\n\n".join("\n".join(lines) for lines in cleaned_pages if lines).strip()
    char_count = len(merged_text)

    warnings: list[str] = []
    is_scanned_warning = char_count < SCANNED_CHAR_THRESHOLD
    if is_scanned_warning:
        warnings.append(
            "Very little selectable text detected — this may be a scanned/image PDF. "
            "Please paste the job description text directly."
        )

    return PDFExtractResult(
        text=merged_text,
        page_count=page_count,
        char_count=char_count,
        is_scanned_warning=is_scanned_warning,
        warnings=warnings,
    )
