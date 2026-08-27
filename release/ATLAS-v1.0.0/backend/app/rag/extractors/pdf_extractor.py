import io
from typing import List
import pypdf
from app.rag.extractors.base import BaseTextExtractor, ExtractedPage, ExtractionError
from app.core.logging import logger


class PDFTextExtractor(BaseTextExtractor):
    """Extracts text page-by-page from PDF documents using pypdf."""

    def extract(self, file_bytes: bytes) -> List[ExtractedPage]:
        if not file_bytes:
            raise ExtractionError("PDF file is empty (0 bytes).")

        try:
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            total_pages = len(reader.pages)
            if total_pages == 0:
                raise ExtractionError("PDF contains 0 pages.")

            pages_data: List[ExtractedPage] = []
            total_text_length = 0

            for idx, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text() or ""
                cleaned_text = page_text.strip()
                if cleaned_text:
                    pages_data.append(ExtractedPage(page_number=idx, text=cleaned_text))
                    total_text_length += len(cleaned_text)

            if total_text_length == 0 or len(pages_data) == 0:
                raise ExtractionError("PDF contains no extractable text (e.g. scanned image without OCR).")

            logger.info("Extracted %d pages (%d chars) from PDF", len(pages_data), total_text_length)
            return pages_data

        except ExtractionError:
            raise
        except Exception as exc:
            logger.error("Failed to parse PDF document: %s", exc)
            raise ExtractionError(f"Failed to parse PDF document: {str(exc)}") from exc
