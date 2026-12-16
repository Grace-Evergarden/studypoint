from collections.abc import Callable

from app.exceptions import APIError

from app.services.pdf.processor import (
    PDFProcessingError,
    extract_text as process_pdf,
)

PDFExtractor = Callable[[bytes], str]


class InvalidPDF(Exception):
    """The document is malformed, encrypted, or has no extractable text."""


class ExtractionLimitExceeded(InvalidPDF):
    """A parser-level resource limit was exceeded."""


class PDFUnavailable(Exception):
    """The extractor cannot serve requests."""


def extract_text(pdf_bytes: bytes) -> str:
    try:
        return process_pdf(pdf_bytes)
    except PDFProcessingError:
        raise InvalidPDF from None


def get_pdf_extractor() -> PDFExtractor:
    return extract_text


def extract_document(extractor: PDFExtractor, data: bytes, max_chars: int) -> str:
    try:
        result = extractor(data)
    except ExtractionLimitExceeded:
        raise APIError(422, "EXTRACTION_LIMIT_EXCEEDED", "PDF extraction limit exceeded.") from None
    except InvalidPDF:
        raise APIError(422, "INVALID_PDF", "PDF could not be extracted.") from None
    except PDFUnavailable:
        raise APIError(503, "PDF_SERVICE_UNAVAILABLE", "PDF extraction is unavailable.") from None
    except Exception:
        raise APIError(503, "PDF_SERVICE_FAILURE", "PDF extraction failed.") from None
    if not isinstance(result, str) or not result.strip() or "\x00" in result:
        raise APIError(422, "INVALID_PDF", "PDF contains no usable text.")
    if len(result) > max_chars:
        raise APIError(422, "EXTRACTION_LIMIT_EXCEEDED", "PDF extraction limit exceeded.")
    return result.strip()
