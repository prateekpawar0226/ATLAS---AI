"""Document text extractors package."""
from app.rag.extractors.base import BaseTextExtractor, ExtractedPage, ExtractionError
from app.rag.extractors.pdf_extractor import PDFTextExtractor
from app.rag.extractors.text_extractor import PlainTextExtractor, MarkdownTextExtractor
from app.rag.extractors.factory import ExtractorFactory

__all__ = [
    "BaseTextExtractor",
    "ExtractedPage",
    "ExtractionError",
    "PDFTextExtractor",
    "PlainTextExtractor",
    "MarkdownTextExtractor",
    "ExtractorFactory",
]
