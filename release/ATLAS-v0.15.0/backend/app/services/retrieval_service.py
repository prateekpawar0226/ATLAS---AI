from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.employee import Employee
from app.rag.embeddings.service import embedding_service
from app.rag.vector_store.sql_vector_store import vector_store
from app.rag.vector_store.base import RetrievedChunk
from app.core.config import settings
from app.core.logging import logger


class RetrievalService:
    """Service handling scoped semantic retrieval across an employee's knowledge base."""

    @staticmethod
    def search_knowledge(
        session: Session,
        employee_id: str,
        query_text: str,
        top_k: Optional[int] = None,
        min_similarity: Optional[float] = None,
        organization_id: Optional[str] = None,
    ) -> List[RetrievedChunk]:
        """Retrieves top relevant chunks scoped strictly to the specified employee and tenant organization."""
        # 1. Verify employee exists and belongs to organization
        query = session.query(Employee).filter(Employee.id == employee_id)
        if organization_id:
            query = query.filter(Employee.organization_id == organization_id)
        employee = query.first()
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee '{employee_id}' not found.",
            )

        trimmed_query = query_text.strip()
        if not trimmed_query:
            return []

        limit = top_k or settings.DEFAULT_TOP_K
        threshold = min_similarity if min_similarity is not None else settings.SIMILARITY_THRESHOLD

        # 2. Embed query
        query_vector = embedding_service.embed_query(trimmed_query)

        # 3. Vector search
        chunks = vector_store.search_similar(
            session=session,
            employee_id=employee_id,
            query_vector=query_vector,
            top_k=limit,
            min_similarity=threshold,
        )

        logger.info(
            "Retrieved %d chunks for employee '%s' (query: '%.30s...', org: '%s')",
            len(chunks),
            employee_id,
            trimmed_query,
            organization_id,
        )
        return chunks


# Global retrieval service instance
retrieval_service = RetrievalService()
