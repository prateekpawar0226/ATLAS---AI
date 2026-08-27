"""Embeddings package."""
from app.rag.embeddings.base import BaseEmbeddingProvider, EmbeddingError
from app.rag.embeddings.openai_embedding import OpenAICompatibleEmbeddingProvider
from app.rag.embeddings.service import EmbeddingService, embedding_service, get_embedding_service

__all__ = [
    "BaseEmbeddingProvider",
    "EmbeddingError",
    "OpenAICompatibleEmbeddingProvider",
    "EmbeddingService",
    "embedding_service",
    "get_embedding_service",
]
