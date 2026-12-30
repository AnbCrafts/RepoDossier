"""Unit tests for PDF JD parser and AST-safe Markdown section splitter."""

from __future__ import annotations

import pymupdf
import pytest

from core.ingestion.md_parser import parse_markdown_sections
from core.ingestion.pdf_parser import PDFParseError, extract_pdf_text


def _make_pdf_bytes(pages: list[str]) -> bytes:
    doc = pymupdf.open()
    for text in pages:
        page = doc.new_page()
        if text:
            page.insert_text((72, 72), text)
    raw = doc.tobytes()
    doc.close()
    return raw


def test_extract_pdf_strips_repeated_header() -> None:
    raw = _make_pdf_bytes(
        [
            "ACME HIRING\nRole: Backend Engineer\nRequires Python and PostgreSQL and Redis experience in production.",
            "ACME HIRING\nResponsibilities:\nBuild distributed queues, observability, and APIs for enterprise users.",
            "ACME HIRING\nNice to have:\nExperience with Kubernetes, Terraform, and CI/CD pipelines at scale.",
        ]
    )
    result = extract_pdf_text(raw)
    assert result.page_count == 3
    assert result.is_scanned_warning is False
    assert "Backend Engineer" in result.text
    assert "ACME HIRING" not in result.text


def test_extract_pdf_warns_on_scanned_or_blank_pdf() -> None:
    raw = _make_pdf_bytes(["", ""])
    result = extract_pdf_text(raw)
    assert result.page_count == 2
    assert result.is_scanned_warning is True
    assert result.warnings


def test_extract_pdf_rejects_too_many_pages() -> None:
    raw = _make_pdf_bytes(["page text"] * 12)
    with pytest.raises(PDFParseError) as exc:
        extract_pdf_text(raw, max_pages=10)
    assert exc.value.code == "PDF_TOO_MANY_PAGES"


def test_extract_pdf_rejects_corrupt_bytes() -> None:
    with pytest.raises(PDFParseError) as exc:
        extract_pdf_text(b"not a real pdf")
    assert exc.value.code == "PDF_CORRUPT"


def test_extract_pdf_rejects_oversized_file() -> None:
    with pytest.raises(PDFParseError) as exc:
        extract_pdf_text(b"x" * 2048, max_bytes=1024)
    assert exc.value.code == "PDF_TOO_LARGE"


def test_markdown_parser_ignores_hash_inside_code_fence() -> None:
    md = """Intro line before headings.

# Architecture
Uses NestJS and Python.

```python
# This is a Python comment, NOT a heading!
print("hello")
```

## Storage
Uses PostgreSQL and Cloudflare R2.
"""
    sections = parse_markdown_sections(md)
    headings = [s.heading for s in sections]
    assert headings == ["Introduction", "Architecture", "Storage"]
    assert "# This is a Python comment" in sections[1].content
    assert sections[2].level == 2
