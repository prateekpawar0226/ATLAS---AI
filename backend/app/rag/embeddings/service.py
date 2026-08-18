from typing import List, Optional
from app.rag.embeddings.base import BaseEmbeddingProvider
from app.rag.embeddings.openai_embedding import OpenAICompatibleEmbeddingProvider


class EmbeddingService:
    """Central Embedding Service managing provider dispatch and test mocking."""

    def __init__(self, provider: Optional[BaseEmbeddingProvider] = None):
        self.provider = provider or OpenAICompatibleEmbeddingProvider()

    def set_provider(self, provider: BaseEmbeddingProvider) -> None:
        """Sets the active embedding provider adapter."""
        self.provider = provider

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        return self.provider.embed_texts(texts)

    def embed_query(self, query: str) -> List[float]:
        return self.provider.embed_query(query)

    @property
    def dimension(self) -> int:
        return self.provider.dimension


# Global embedding service singleton
embedding_service = EmbeddingService()


def get_embedding_service() -> EmbeddingService:
    """FastAPI dependency for EmbeddingService."""
    return embedding_service
