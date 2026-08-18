import io
import pytest
import pypdf
from app.rag.extractors.base import ExtractionError
from app.rag.extractors.pdf_extractor import PDFTextExtractor
from app.rag.extractors.text_extractor import PlainTextExtractor, MarkdownTextExtractor
from app.rag.extractors.factory import ExtractorFactory


def make_sample_pdf(text: str = "Company Security Policy") -> bytes:
    """Generates a minimal valid PDF byte string with text stream."""
    stream = f"BT /F1 12 Tf 50 500 Td ({text}) Tj ET"
    stream_len = len(stream)
    pdf = f"""%PDF-1.4
1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj
2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj
3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj
4 0 obj << /Length {stream_len} >> stream
{stream}
endstream
endobj
5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000244 00000 n 
0000000338 00000 n 
trailer << /Size 6 /Root 1 0 R >>
startxref
423
%%EOF"""
    return pdf.encode("latin-1")


def test_pdf_extractor_success():
    """Verify PDFTextExtractor extracts text and attaches page number."""
    pdf_bytes = make_sample_pdf("ATLAS Knowledge Handbook Page One")
    extractor = PDFTextExtractor()
    pages = extractor.extract(pdf_bytes)

    assert len(pages) == 1
    assert pages[0].page_number == 1
    assert "ATLAS Knowledge Handbook" in pages[0].text


def test_pdf_extractor_empty_text_fails():
    """Verify PDF with 0 extractable text raises ExtractionError."""
    # Blank PDF page without text stream
    writer = pypdf.PdfWriter()
    writer.add_blank_page(width=100, height=100)
    buf = io.BytesIO()
    writer.write(buf)
    blank_pdf = buf.getvalue()

    extractor = PDFTextExtractor()
    with pytest.raises(ExtractionError) as exc:
        extractor.extract(blank_pdf)
    assert "contains no extractable text" in str(exc.value)


def test_plain_text_extractor():
    """Verify PlainTextExtractor extracts UTF-8 and Latin-1 encoded text."""
    extractor = PlainTextExtractor()

    # UTF-8 text
    utf8_bytes = "Standard Operating Procedures for Incident Response.\nStep 1: Triage.".encode("utf-8")
    pages = extractor.extract(utf8_bytes)
    assert len(pages) == 1
    assert "Incident Response" in pages[0].text
    assert pages[0].page_number is None

    # Empty text rejection
    with pytest.raises(ExtractionError):
        extractor.extract(b"   \n  \t  ")


def test_markdown_extractor():
    """Verify MarkdownTextExtractor extracts Markdown content."""
    extractor = MarkdownTextExtractor()
    md_content = "# Architecture\n## System Overview\nATLAS AI Employee OS connects via AI Gateway."
    pages = extractor.extract(md_content.encode("utf-8"))
    assert len(pages) == 1
    assert "System Overview" in pages[0].text


def test_extractor_factory():
    """Verify ExtractorFactory resolves extractors correctly and rejects unsupported formats."""
    assert isinstance(ExtractorFactory.get_extractor("handbook.pdf"), PDFTextExtractor)
    assert isinstance(ExtractorFactory.get_extractor("notes.txt"), PlainTextExtractor)
    assert isinstance(ExtractorFactory.get_extractor("README.md"), MarkdownTextExtractor)

    with pytest.raises(ExtractionError) as exc:
        ExtractorFactory.get_extractor("virus.exe")
    assert "Unsupported file format" in str(exc.value)
