"""Document storage abstractions."""
from app.storage.base import BaseDocumentStorage
from app.storage.local_storage import LocalDocumentStorage, document_storage

__all__ = ["BaseDocumentStorage", "LocalDocumentStorage", "document_storage"]
