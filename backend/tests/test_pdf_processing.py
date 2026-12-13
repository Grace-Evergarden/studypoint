
from io import BytesIO

import pytest
from pypdf import PdfWriter

from app.services.pdf.processor import (
    PDFProcessingError,
    extract_text,
)


def create_pdf(text="Hello StudyPoint"):
    """Create a small PDF for testing."""
    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=300)

    # A blank PDF is enough for structural tests.
    # Text extraction tests will use a separate fixture later.
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def test_empty_file_is_rejected():
    with pytest.raises(PDFProcessingError):
        extract_text(b"")


def test_invalid_file_is_rejected():
    with pytest.raises(PDFProcessingError):
        extract_text(b"This is not a PDF")


def test_file_over_10mb_is_rejected():
    oversized_pdf = b"%PDF-" + b"A" * (10 * 1024 * 1024)
    with pytest.raises(PDFProcessingError, match="10 MB"):
        extract_text(oversized_pdf)


def test_pdf_without_text_is_rejected():
    pdf_content = create_pdf()
    with pytest.raises(PDFProcessingError, match="no extractable text"):
        extract_text(pdf_content)


def test_valid_pdf_text_is_extracted():
    from reportlab.pdfgen import canvas

    output = BytesIO()
    pdf = canvas.Canvas(output)
    pdf.drawString(50, 750, "Hello StudyPoint")
    pdf.save()

    result = extract_text(output.getvalue())

    assert "Hello StudyPoint" in result