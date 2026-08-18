from abc import ABC, abstractmethod
from typing import List


class EmbeddingError(Exception):
    """Raised when generating embeddings fails."""
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class BaseEmbeddingProvider(ABC):
    """Abstract interface for text embedding models."""

    @abstractmethod
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generates embedding vectors for a batch of text strings."""
        pass

    def embed_query(self, text: str) -> List[float]:
        """Generates embedding vector for a single query string."""
        results = self.embed_texts([text])
        if not results:
            raise EmbeddingError("Embedding provider returned empty result for query.")
        return results[0]

    @property
    @abstractmethod
    def dimension(self) -> int:
        """Returns the embedding vector dimension size."""
        pass
