from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.document import DocumentResponse
from app.schemas.knowledge import KnowledgeSearchResponse, KnowledgeSearchResult
from app.services.document_service import DocumentService
from app.services.retrieval_service import retrieval_service
from app.core.logging import logger

router = APIRouter(tags=["Knowledge"])


@router.post(
    "/employees/{employee_id}/knowledge/documents",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload and ingest knowledge document",
)
async def upload_document(
    employee_id: str,
    file: UploadFile = File(..., description="Knowledge file (.pdf, .txt, .md)"),
    db: Session = Depends(get_db),
):
    """Uploads a document, extracts text, chunks, embeds, and indexes for semantic retrieval."""
    try:
        content_bytes = await file.read()
        filename = file.filename or "unnamed_document"
        mime_type = file.content_type

        document = DocumentService.upload_document(
            session=db,
            employee_id=employee_id,
            filename=filename,
            file_bytes=content_bytes,
            mime_type=mime_type,
        )
        return document
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Failed to ingest document for employee %s: %s", employee_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to ingest uploaded document.",
        ) from exc


@router.get(
    "/employees/{employee_id}/knowledge/documents",
    response_model=List[DocumentResponse],
    summary="List all documents for an employee",
)
def list_documents(
    employee_id: str,
    db: Session = Depends(get_db),
):
    """Lists all uploaded knowledge documents and processing statuses for an employee."""
    return DocumentService.list_documents(session=db, employee_id=employee_id)


@router.get(
    "/employees/{employee_id}/knowledge/documents/{document_id}",
    response_model=DocumentResponse,
    summary="Get document details by ID",
)
def get_document(
    employee_id: str,
    document_id: str,
    db: Session = Depends(get_db),
):
    """Retrieves document metadata, status, and chunk count."""
    return DocumentService.get_document(
        session=db,
        employee_id=employee_id,
        document_id=document_id,
    )


@router.delete(
    "/employees/{employee_id}/knowledge/documents/{document_id}",
    response_model=DocumentResponse,
    summary="Delete a knowledge document",
)
def delete_document(
    employee_id: str,
    document_id: str,
    db: Session = Depends(get_db),
):
    """Deletes a document, cascades its vector chunks, and removes stored file."""
    return DocumentService.delete_document(
        session=db,
        employee_id=employee_id,
        document_id=document_id,
    )


@router.get(
    "/employees/{employee_id}/knowledge/search",
    response_model=KnowledgeSearchResponse,
    summary="Search employee knowledge base",
)
def search_knowledge(
    employee_id: str,
    query: str = Query(..., min_length=1, description="Semantic search query"),
    top_k: Optional[int] = Query(3, ge=1, le=20, description="Max results to return"),
    min_similarity: Optional[float] = Query(0.30, ge=0.0, le=1.0, description="Minimum similarity score"),
    db: Session = Depends(get_db),
):
    """Performs semantic vector search across the employee's indexed knowledge chunks."""
    chunks = retrieval_service.search_knowledge(
        session=db,
        employee_id=employee_id,
        query_text=query,
        top_k=top_k,
        min_similarity=min_similarity,
    )

    results = [
        KnowledgeSearchResult(
            chunk_id=c.chunk_id,
            document_id=c.document_id,
            filename=c.filename,
            content=c.content,
            page_number=c.page_number,
            similarity=c.similarity,
        )
        for c in chunks
    ]

    return KnowledgeSearchResponse(
        query=query,
        results=results,
        total_results=len(results),
    )
