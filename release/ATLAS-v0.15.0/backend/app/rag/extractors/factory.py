import os
from typing import Optional
from app.rag.extractors.base import BaseTextExtractor, ExtractionError
from app.rag.extractors.pdf_extractor import PDFTextExtractor
from app.rag.extractors.text_extractor import PlainTextExtractor, MarkdownTextExtractor


class ExtractorFactory:
    """Factory creating appropriate text extractor based on filename and MIME type."""

    @staticmethod
    def get_extractor(filename: str, mime_type: Optional[str] = None) -> BaseTextExtractor:
        ext = os.path.splitext(filename)[1].lower()

        if ext == ".pdf" or mime_type == "application/pdf":
            return PDFTextExtractor()
        elif ext in [".txt", ".text", ".log"] or mime_type == "text/plain":
            return PlainTextExtractor()
        elif ext in [".md", ".markdown"] or mime_type in ["text/markdown", "text/x-markdown"]:
            return MarkdownTextExtractor()
        else:
            raise ExtractionError(f"Unsupported file format '{ext}'. Supported formats: .pdf, .txt, .md")
