import re
from typing import List, Optional
from pydantic import BaseModel
from app.rag.extractors.base import ExtractedPage
from app.core.config import settings


class RawChunk(BaseModel):
    """Represents a chunk of text ready for embedding and indexing."""
    chunk_index: int
    content: str
    token_count: int
    page_number: Optional[int] = None


class ChunkingService:
    """Deterministic chunking service that preserves page boundaries and document order."""

    def __init__(
        self,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
    ):
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP

    @staticmethod
    def estimate_token_count(text: str) -> int:
        """Estimates token count (~4 chars/token or word split)."""
        words = text.split()
        return max(1, len(words))

    def _split_text_into_chunks(self, text: str, page_number: Optional[int], start_index: int) -> List[RawChunk]:
        """Splits text into overlapping chunks respecting sentence/newline boundaries where possible."""
        chunks: List[RawChunk] = []
        text = text.strip()
        if not text:
            return chunks

        # If text is smaller than chunk_size, produce one chunk
        if len(text) <= self.chunk_size:
            chunks.append(
                RawChunk(
                    chunk_index=start_index,
                    content=text,
                    token_count=self.estimate_token_count(text),
                    page_number=page_number,
                )
            )
            return chunks

        # Sliding window with boundary awareness
        pos = 0
        current_idx = start_index
        text_len = len(text)

        while pos < text_len:
            end = min(pos + self.chunk_size, text_len)

            # Try to break on paragraph or sentence boundary if not at end
            if end < text_len:
                # Look backwards for paragraph newline or sentence terminator
                lookback_window = text[max(pos + self.chunk_size // 2, pos):end]
                boundary_match = None

                # Search for double newline or sentence ending
                for match in re.finditer(r'(\n\n|\.\s+|\?\s+|\!\s+)', lookback_window):
                    boundary_match = match

                if boundary_match:
                    relative_pos = max(pos + self.chunk_size // 2, pos) + boundary_match.end()
                    end = relative_pos

            chunk_text = text[pos:end].strip()
            if chunk_text:
                chunks.append(
                    RawChunk(
                        chunk_index=current_idx,
                        content=chunk_text,
                        token_count=self.estimate_token_count(chunk_text),
                        page_number=page_number,
                    )
                )
                current_idx += 1

            if end >= text_len:
                break

            # Advance with overlap
            pos = max(pos + 1, end - self.chunk_overlap)

        return chunks

    def chunk_pages(
        self,
        pages: List[ExtractedPage],
    ) -> List[RawChunk]:
        """Chunks a list of extracted pages into indexed RawChunks."""
        all_chunks: List[RawChunk] = []
        current_index = 0

        for page in pages:
            page_chunks = self._split_text_into_chunks(
                text=page.text,
                page_number=page.page_number,
                start_index=current_index,
            )
            all_chunks.extend(page_chunks)
            current_index += len(page_chunks)

        return all_chunks


# Global chunker instance
chunker = ChunkingService()
