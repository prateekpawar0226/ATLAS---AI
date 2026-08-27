import hashlib
import os
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.employee import Employee
from app.storage.local_storage import document_storage
from app.rag.extractors.factory import ExtractorFactory
from app.rag.extractors.base import ExtractionError
from app.rag.chunker import chunker
from app.rag.embeddings.service import embedding_service
from app.rag.vector_store.sql_vector_store import vector_store
from app.core.config import settings
from app.core.logging import logger


class DocumentService:
    """Service handling document ingestion, validation, processing pipeline, and lifecycle."""

    @staticmethod
    def calculate_checksum(file_bytes: bytes) -> str:
        """Computes SHA-256 checksum of file bytes."""
        return hashlib.sha256(file_bytes).hexdigest()

    @classmethod
    def validate_upload(cls, filename: str, file_bytes: bytes) -> None:
        """Validates file format and size limits."""
        if not file_bytes or len(file_bytes) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty (0 bytes).",
            )

        if len(file_bytes) > settings.MAX_UPLOAD_SIZE_BYTES:
            max_mb = settings.MAX_UPLOAD_SIZE_BYTES / (1024 * 1024)
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File exceeds maximum allowed size of {max_mb:.1f} MB.",
            )

        ext = os.path.splitext(filename)[1].lower()
        if ext not in settings.ALLOWED_EXTENSIONS:
            allowed = ", ".join(settings.ALLOWED_EXTENSIONS)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file format '{ext}'. Allowed extensions: {allowed}",
            )

    @classmethod
    def upload_document(
        cls,
        session: Session,
        employee_id: str,
        filename: str,
        file_bytes: bytes,
        mime_type: Optional[str] = None,
        organization_id: Optional[str] = None,
    ) -> Document:
        """Validates, stores metadata, and synchronously processes an uploaded document."""
        # 1. Validate employee
        query = session.query(Employee).filter(Employee.id == employee_id)
        if organization_id:
            query = query.filter(Employee.organization_id == organization_id)
        employee = query.first()
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID '{employee_id}' not found.",
            )
        if employee.status == "archived":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot upload knowledge documents for an archived employee.",
            )

        # 2. Validate file
        cls.validate_upload(filename=filename, file_bytes=file_bytes)

        # 3. Checksum & Duplicate Prevention
        checksum = cls.calculate_checksum(file_bytes)
        existing_doc = (
            session.query(Document)
            .filter(
                Document.employee_id == employee_id,
                Document.checksum == checksum,
                Document.status != "failed",
            )
            .first()
        )
        if existing_doc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Document with identical content already exists for this employee ('{existing_doc.original_filename}').",
            )

        # 4. Save file to storage
        detected_mime = mime_type or "application/octet-stream"
        stored_path = document_storage.save_file(file_bytes=file_bytes, filename=filename)

        # 5. Create initial document record
        final_org_id = organization_id or employee.organization_id
        document = Document(
            organization_id=final_org_id,
            employee_id=employee_id,
            filename=stored_path,
            original_filename=filename,
            mime_type=detected_mime,
            file_size=len(file_bytes),
            checksum=checksum,
            status="uploaded",
            chunk_count=0,
        )
        session.add(document)
        session.commit()
        session.refresh(document)

        # 6. Execute processing pipeline
        cls.process_document(session=session, document_id=document.id, file_bytes=file_bytes)
        session.refresh(document)
        return document

    @classmethod
    def process_document(
        cls,
        session: Session,
        document_id: str,
        file_bytes: Optional[bytes] = None,
    ) -> None:
        """Executes the extraction -> chunking -> embedding -> indexing pipeline."""
        document = session.query(Document).filter(Document.id == document_id).first()
        if not document:
            return

        document.status = "processing"
        session.commit()

        try:
            # 1. Read bytes if not supplied
            if file_bytes is None:
                file_bytes = document_storage.read_file(document.filename)

            # 2. Extract text
            extractor = ExtractorFactory.get_extractor(
                filename=document.original_filename,
                mime_type=document.mime_type,
            )
            pages = extractor.extract(file_bytes)

            # 3. Chunk extracted text
            raw_chunks = chunker.chunk_pages(pages)
            if not raw_chunks:
                raise ExtractionError("Document produced 0 text chunks after processing.")

            # 4. Generate embeddings
            chunk_texts = [rc.content for rc in raw_chunks]
            embeddings = embedding_service.embed_texts(chunk_texts)

            if len(embeddings) != len(raw_chunks):
                raise ValueError("Mismatch between generated embeddings count and chunks count.")

            # 5. Build DocumentChunk entities
            chunk_entities: List[DocumentChunk] = []
            for raw_chunk, emb in zip(raw_chunks, embeddings):
                chunk_entity = DocumentChunk(
                    document_id=document.id,
                    employee_id=document.employee_id,
                    chunk_index=raw_chunk.chunk_index,
                    content=raw_chunk.content,
                    token_count=raw_chunk.token_count,
                    page_number=raw_chunk.page_number,
                    embedding=emb,
                )
                chunk_entities.append(chunk_entity)

            # 6. Store chunks in database
            vector_store.add_chunks(session=session, chunks=chunk_entities)

            # 7. Update document status to READY
            document.status = "ready"
            document.chunk_count = len(chunk_entities)
            document.processing_error = None
            session.commit()
            logger.info(
                "Document %s successfully processed into %d indexed chunks",
                document.id,
                len(chunk_entities),
            )

        except Exception as exc:
            logger.error("Document processing failed for %s: %s", document_id, exc)
            session.rollback()
            # Reload document in new transaction to record failure
            failed_doc = session.query(Document).filter(Document.id == document_id).first()
            if failed_doc:
                failed_doc.status = "failed"
                # Record safe user-facing error message
                error_msg = str(exc)
                if len(error_msg) > 300:
                    error_msg = error_msg[:297] + "..."
                failed_doc.processing_error = error_msg
                session.commit()

    @staticmethod
    def get_document(session: Session, employee_id: str, document_id: str, organization_id: Optional[str] = None) -> Document:
        """Retrieves a document by employee ID and document ID."""
        query = (
            session.query(Document)
            .filter(
                Document.id == document_id,
                Document.employee_id == employee_id,
            )
        )
        if organization_id:
            query = query.filter(Document.organization_id == organization_id)
        doc = query.first()
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document '{document_id}' not found for employee '{employee_id}'.",
            )
        return doc

    @staticmethod
    def list_documents(session: Session, employee_id: str, organization_id: Optional[str] = None) -> List[Document]:
        """Lists all documents for an employee."""
        # Verify employee exists
        emp_query = session.query(Employee).filter(Employee.id == employee_id)
        if organization_id:
            emp_query = emp_query.filter(Employee.organization_id == organization_id)
        emp = emp_query.first()
        if not emp:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee '{employee_id}' not found.",
            )

        query = session.query(Document).filter(Document.employee_id == employee_id)
        if organization_id:
            query = query.filter(Document.organization_id == organization_id)
        return query.order_by(Document.created_at.desc()).all()

    @staticmethod
    def delete_document(session: Session, employee_id: str, document_id: str, organization_id: Optional[str] = None) -> Document:
        """Deletes a document, its database chunks, and storage file."""
        query = (
            session.query(Document)
            .filter(
                Document.id == document_id,
                Document.employee_id == employee_id,
            )
        )
        if organization_id:
            query = query.filter(Document.organization_id == organization_id)
        doc = query.first()
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document '{document_id}' not found for employee '{employee_id}'.",
            )

        # Delete physical file
        document_storage.delete_file(doc.filename)

        # Delete from DB
        session.delete(doc)
        session.commit()
        logger.info("Deleted document %s and associated chunks", document_id)
        return doc
