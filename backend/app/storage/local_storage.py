import os
import re
from pathlib import Path
from typing import Optional
from app.storage.base import BaseDocumentStorage
from app.core.config import settings
from app.core.logging import logger


class LocalDocumentStorage(BaseDocumentStorage):
    """Local filesystem implementation of BaseDocumentStorage."""

    def __init__(self, base_dir: Optional[str] = None):
        if base_dir is None:
            # Resolve relative to backend directory or workspace root
            self.base_dir = Path(__file__).resolve().parent.parent.parent / settings.STORAGE_DIR
        else:
            self.base_dir = Path(base_dir)

        self.base_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Removes dangerous characters and path traversal components."""
        cleaned = os.path.basename(filename.replace("\\", "/"))
        # Keep alphanumeric, dashes, dots, underscores
        cleaned = re.sub(r'[^a-zA-Z0-9_.-]', '_', cleaned)
        return cleaned or "unnamed_document"

    def save_file(self, file_bytes: bytes, filename: str) -> str:
        """Saves file to local disk and returns relative storage path."""
        safe_name = self.sanitize_filename(filename)
        target_path = self.base_dir / safe_name

        # Avoid collision
        counter = 1
        stem = target_path.stem
        suffix = target_path.suffix
        while target_path.exists():
            target_path = self.base_dir / f"{stem}_{counter}{suffix}"
            counter += 1

        with open(target_path, "wb") as f:
            f.write(file_bytes)

        logger.info("Saved document to local storage: %s", target_path)
        return str(target_path)

    def read_file(self, storage_path: str) -> bytes:
        """Reads file bytes from disk."""
        path = Path(storage_path)
        if not path.exists():
            raise FileNotFoundError(f"Storage file '{storage_path}' not found.")
        with open(path, "rb") as f:
            return f.read()

    def delete_file(self, storage_path: str) -> None:
        """Deletes file from disk if it exists."""
        path = Path(storage_path)
        if path.exists():
            try:
                path.unlink()
                logger.info("Deleted document from local storage: %s", storage_path)
            except Exception as exc:
                logger.warning("Could not delete file %s: %s", storage_path, exc)


# Global storage instance
document_storage = LocalDocumentStorage()
