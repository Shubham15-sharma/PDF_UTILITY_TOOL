"""PDF extraction helpers for the PDF Utility Tool application."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, List, Sequence

from PyPDF2 import PdfReader, PdfWriter

from .logger import get_logger

ProgressCallback = Callable[[int, str], None]


class PDFExtractError(Exception):
    """Raised when the extraction workflow cannot complete."""


logger = get_logger()
_PAGE_TOKEN = re.compile(r"^\d+(?:\s*-\s*\d+)?$")


def _load_reader(pdf_path: Path) -> PdfReader:
    """Load a PDF reader and raise a friendly error on failure."""

    if not pdf_path.exists():
        raise PDFExtractError(f"File not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise PDFExtractError(f"Unsupported file type: {pdf_path.name}")

    try:
        reader = PdfReader(str(pdf_path))
        if reader.is_encrypted:
            decrypted = reader.decrypt("")
            if decrypted == 0:
                raise PDFExtractError(f"Encrypted PDF files are not supported: {pdf_path.name}")
        _ = len(reader.pages)
    except PDFExtractError:
        raise
    except Exception as exc:  # pragma: no cover - library-level validation
        raise PDFExtractError(f"Could not read PDF file '{pdf_path.name}': {exc}") from exc

    return reader


def parse_page_spec(page_spec: str, total_pages: int) -> List[int]:
    """Parse a page specification string into zero-based page indexes.

    Supported formats include single pages, comma-separated pages, page ranges,
    and combinations such as '1,3,5-8'.
    """

    if not page_spec or not page_spec.strip():
        raise PDFExtractError("Page field cannot be empty.")

    ordered_pages: List[int] = []
    seen_pages: set[int] = set()

    for token in page_spec.split(","):
        cleaned_token = token.strip()
        if not cleaned_token:
            raise PDFExtractError("Page field contains an empty segment.")
        if not _PAGE_TOKEN.match(cleaned_token):
            raise PDFExtractError(
                "Invalid page format. Use values like 5, 1,3,7, 4-10, or 1,3,5-8."
            )

        if "-" in cleaned_token:
            start_text, end_text = [part.strip() for part in cleaned_token.split("-", 1)]
            start_page = int(start_text)
            end_page = int(end_text)
            if start_page > end_page:
                raise PDFExtractError(
                    f"Invalid page range '{cleaned_token}'. The start page must be less than or equal to the end page."
                )
            page_numbers = range(start_page, end_page + 1)
        else:
            page_numbers = [int(cleaned_token)]

        for page_number in page_numbers:
            if page_number < 1:
                raise PDFExtractError("Page numbers must be greater than zero.")
            if page_number > total_pages:
                raise PDFExtractError(
                    f"Page number {page_number} exceeds the document length of {total_pages} pages."
                )
            zero_based_index = page_number - 1
            if zero_based_index not in seen_pages:
                ordered_pages.append(zero_based_index)
                seen_pages.add(zero_based_index)

    if not ordered_pages:
        raise PDFExtractError("No valid pages were found in the supplied range.")

    return ordered_pages


def extract_pages(
    input_pdf: str,
    page_spec: str,
    output_file: str,
    progress_callback: ProgressCallback | None = None,
) -> Path:
    """Extract selected pages from a PDF and write them to a new file."""

    pdf_path = Path(input_pdf)
    reader = _load_reader(pdf_path)
    total_pages = len(reader.pages)
    selected_indexes = parse_page_spec(page_spec, total_pages)

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    writer = PdfWriter()
    try:
        total_selected = len(selected_indexes)
        for position, page_index in enumerate(selected_indexes, start=1):
            if progress_callback:
                progress_callback(
                    int(((position - 1) / total_selected) * 100),
                    f"Adding page {page_index + 1}",
                )
            writer.add_page(reader.pages[page_index])

        with output_path.open("wb") as output_stream:
            writer.write(output_stream)

        logger.info("Extraction completed: %s -> %s", pdf_path, output_path)
        if progress_callback:
            progress_callback(100, "Extraction completed")
        return output_path
    except PermissionError as exc:
        raise PDFExtractError(f"Permission denied: {exc}") from exc
    except Exception as exc:
        raise PDFExtractError(f"Extraction failed: {exc}") from exc
