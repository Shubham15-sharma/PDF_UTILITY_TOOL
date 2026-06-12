"""PDF merge helpers for the PDF Utility Tool application."""
from __future__ import annotations

from pathlib import Path
from typing import Callable, Sequence

from PyPDF2 import PdfMerger, PdfReader

from .logger import get_logger

ProgressCallback = Callable[[int, str], None]


class PDFMergeError(Exception):
    """Raised when the merge workflow cannot complete."""


logger = get_logger()


def _validate_pdf(path: Path) -> int:
    """Validate that the file exists and is a readable PDF."""

    if not path.exists():
        raise PDFMergeError(f"File not found: {path}")
    if not path.is_file():
        raise PDFMergeError(f"Invalid file path: {path}")
    if path.suffix.lower() != ".pdf":
        raise PDFMergeError(f"Unsupported file type: {path.name}")

    try:
        reader = PdfReader(str(path))
        if reader.is_encrypted:
            decrypted = reader.decrypt("")
            if decrypted == 0:
                raise PDFMergeError(f"Encrypted PDF files are not supported: {path.name}")
        page_count = len(reader.pages)
    except PDFMergeError:
        raise
    except Exception as exc:  # pragma: no cover - library-level validation
        raise PDFMergeError(f"Could not read PDF file '{path.name}': {exc}") from exc

    if page_count <= 0:
        raise PDFMergeError(f"PDF file contains no pages: {path.name}")
    return page_count


def merge_pdfs(
    input_files: Sequence[str],
    output_file: str,
    progress_callback: ProgressCallback | None = None,
) -> Path:
    """Merge a list of PDF files into a single file."""

    if not input_files:
        raise PDFMergeError("No PDF files were selected.")

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    normalized_inputs = [Path(file_path) for file_path in input_files]
    merger = PdfMerger()

    try:
        total_files = len(normalized_inputs)
        for index, pdf_path in enumerate(normalized_inputs, start=1):
            page_count = _validate_pdf(pdf_path)
            if progress_callback:
                progress_callback(
                    int(((index - 1) / total_files) * 100),
                    f"Validating {pdf_path.name} ({page_count} pages)",
                )
            logger.info("Merging input file: %s", pdf_path)
            merger.append(str(pdf_path))
            if progress_callback:
                progress_callback(int((index / total_files) * 100), f"Merged {pdf_path.name}")

        with output_path.open("wb") as output_stream:
            merger.write(output_stream)

        logger.info("Merge completed: %s", output_path)
        if progress_callback:
            progress_callback(100, "Merge completed")
        return output_path
    except PermissionError as exc:
        raise PDFMergeError(f"Permission denied: {exc}") from exc
    except Exception as exc:
        raise PDFMergeError(f"Merge failed: {exc}") from exc
    finally:
        merger.close()
