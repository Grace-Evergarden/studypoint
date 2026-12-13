
from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PdfReadError


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


class PDFProcessingError(Exception):
    """Raised when a PDF cannot be processed."""


def extract_text(file_content: bytes) -> str:
    """
    Validate a PDF and extract its text.

    Args:
        file_content: Raw PDF file bytes.

    Returns:
        Extracted and cleaned text.

    Raises:
        PDFProcessingError: If the PDF is invalid, too large,
        corrupted, or contains no extractable text.
    """

    if not file_content:
        raise PDFProcessingError("The uploaded file is empty.")

    if len(file_content) > MAX_FILE_SIZE:
        raise PDFProcessingError("PDF exceeds the 10 MB limit.")

    if not file_content.startswith(b"%PDF-"):
        raise PDFProcessingError("Invalid PDF file.")

    try:
        reader = PdfReader(BytesIO(file_content), strict=True)

        if reader.is_encrypted:
            raise PDFProcessingError("Encrypted PDFs are not supported.")

        extracted_pages = []

        for page in reader.pages:
            page_text = page.extract_text() or ""
            extracted_pages.append(page_text)

        text = "\n".join(extracted_pages).strip()

        if not text:
            raise PDFProcessingError(
                "PDF contains no extractable text."
            )

        return text

    except PDFProcessingError:
        raise

    except (PdfReadError, ValueError, OSError) as error:
        raise PDFProcessingError(
            "The PDF is corrupted or cannot be read."
        ) from error
