from abc import ABC, abstractmethod


class BaseDocumentStorage(ABC):
    """Abstract interface for document file persistence."""

    @abstractmethod
    def save_file(self, file_bytes: bytes, filename: str) -> str:
        """Saves raw file bytes and returns the stored file path/key."""
        pass

    @abstractmethod
    def read_file(self, storage_path: str) -> bytes:
        """Reads file bytes from storage path."""
        pass

    @abstractmethod
    def delete_file(self, storage_path: str) -> None:
        """Deletes file from storage."""
        pass
