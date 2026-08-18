import math
from typing import List
from sqlalchemy.orm import Session
from app.rag.vector_store.base import BaseVectorStore, RetrievedChunk
from app.models.document_chunk import DocumentChunk
from app.models.document import Document
from app.core.logging import logger


class SQLVectorStore(BaseVectorStore):
    """PostgreSQL / SQL-compatible vector store with employee-scoped cosine retrieval."""

    @staticmethod
    def _cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
        """Calculates cosine similarity between two float vectors."""
        if not vec_a or not vec_b or len(vec_a) != len(vec_b):
            return 0.0

        dot = 0.0
        norm_a = 0.0
        norm_b = 0.0

        for a, b in zip(vec_a, vec_b):
            dot += a * b
            norm_a += a * a
            norm_b += b * b

        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0

        return dot / (math.sqrt(norm_a) * math.sqrt(norm_b))

    def add_chunks(self, session: Session, chunks: List[DocumentChunk]) -> None:
        """Adds a list of chunks to the database session."""
        session.add_all(chunks)
        session.flush()

    def search_similar(
        self,
        session: Session,
        employee_id: str,
        query_vector: List[float],
        top_k: int = 3,
        min_similarity: float = 0.50,
    ) -> List[RetrievedChunk]:
        """Searches for chunks belonging strictly to employee_id with ready documents."""
        # Query chunks joined with Document where employee matches and status is ready
        results = (
            session.query(DocumentChunk, Document.original_filename)
            .join(Document, DocumentChunk.document_id == Document.id)
            .filter(
                DocumentChunk.employee_id == employee_id,
                Document.status == "ready",
            )
            .all()
        )

        if not results:
            return []

        scored_chunks: List[RetrievedChunk] = []

        for chunk, filename in results:
            embedding = chunk.embedding
            if not isinstance(embedding, list):
                continue

            similarity = self._cosine_similarity(query_vector, embedding)
            if similarity >= min_similarity:
                scored_chunks.append(
                    RetrievedChunk(
                        chunk_id=chunk.id,
                        document_id=chunk.document_id,
                        filename=filename,
                        content=chunk.content,
                        page_number=chunk.page_number,
                        similarity=round(float(similarity), 4),
                    )
                )

        # Sort descending by similarity
        scored_chunks.sort(key=lambda x: x.similarity, reverse=True)

        selected = scored_chunks[:top_k]
        logger.info(
            "Scoped search for employee %s: found %d matches (returning top %d)",
            employee_id,
            len(scored_chunks),
            len(selected),
        )
        return selected


# Global vector store instance
vector_store = SQLVectorStore()
