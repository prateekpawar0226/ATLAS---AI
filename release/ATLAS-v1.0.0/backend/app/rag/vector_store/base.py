from abc import ABC, abstractmethod
from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.models.document_chunk import DocumentChunk


class RetrievedChunk(BaseModel):
    """Represents a retrieved document chunk with similarity score and source metadata."""
    chunk_id: str
    document_id: str
    filename: str
    content: str
    page_number: Optional[int] = None
    similarity: float


class BaseVectorStore(ABC):
    """Abstract interface for vector indexing and similarity retrieval."""

    @abstractmethod
    def add_chunks(self, session: Session, chunks: List[DocumentChunk]) -> None:
        """Stores chunks into the database."""
        pass

    @abstractmethod
    def search_similar(
        self,
        session: Session,
        employee_id: str,
        query_vector: List[float],
        top_k: int = 3,
        min_similarity: float = 0.50,
    ) -> List[RetrievedChunk]:
        """Searches for top-K chunks scoped strictly to the employee."""
        pass
