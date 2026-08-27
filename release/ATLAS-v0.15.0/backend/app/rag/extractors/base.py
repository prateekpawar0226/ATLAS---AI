from abc import ABC, abstractmethod
from typing import List, Optional
from pydantic import BaseModel


class ExtractedPage(BaseModel):
    """Represents text extracted from a specific page or section of a document."""
    page_number: Optional[int] = None
    text: str


class ExtractionError(Exception):
    """Raised when document extraction fails or produces no valid text."""
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class BaseTextExtractor(ABC):
    """Abstract interface for extracting text content from raw file bytes."""

    @abstractmethod
    def extract(self, file_bytes: bytes) -> List[ExtractedPage]:
        """Extracts text content and returns a list of ExtractedPage objects.
        
        Raises:
            ExtractionError: If document is corrupt, unparseable, or empty.
        """
        pass
