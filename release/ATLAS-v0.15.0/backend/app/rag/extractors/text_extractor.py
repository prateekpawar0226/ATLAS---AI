from typing import List
from app.rag.extractors.base import BaseTextExtractor, ExtractedPage, ExtractionError


class PlainTextExtractor(BaseTextExtractor):
    """Extracts text from plain text files (.txt)."""

    def extract(self, file_bytes: bytes) -> List[ExtractedPage]:
        if not file_bytes:
            raise ExtractionError("Text file is empty (0 bytes).")

        text = None
        for encoding in ["utf-8", "utf-8-sig", "latin-1", "cp1252"]:
            try:
                text = file_bytes.decode(encoding)
                break
            except UnicodeDecodeError:
                continue

        if text is None:
            raise ExtractionError("Unable to decode text file using supported encodings.")

        cleaned = text.strip()
        if not cleaned:
            raise ExtractionError("Text file contains no extractable content.")

        return [ExtractedPage(page_number=None, text=cleaned)]


class MarkdownTextExtractor(BaseTextExtractor):
    """Extracts text from Markdown files (.md, .markdown)."""

    def extract(self, file_bytes: bytes) -> List[ExtractedPage]:
        if not file_bytes:
            raise ExtractionError("Markdown file is empty (0 bytes).")

        try:
            text = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            try:
                text = file_bytes.decode("latin-1")
            except Exception as exc:
                raise ExtractionError("Failed to decode markdown file.") from exc

        cleaned = text.strip()
        if not cleaned:
            raise ExtractionError("Markdown file contains no extractable content.")

        return [ExtractedPage(page_number=None, text=cleaned)]
