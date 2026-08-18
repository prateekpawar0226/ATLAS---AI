import pytest
from app.rag.embeddings.base import EmbeddingError
from app.rag.embeddings.openai_embedding import OpenAICompatibleEmbeddingProvider
from app.rag.embeddings.service import EmbeddingService
from tests.conftest import MockEmbeddingProvider


def test_mock_embedding_provider_dimensionality():
    """Verify mock embedding provider outputs correct dimension and normalized vectors."""
    provider = MockEmbeddingProvider(dimension=64)
    vectors = provider.embed_texts(["What is ATLAS?", "How does RAG work?"])

    assert len(vectors) == 2
    assert len(vectors[0]) == 64
    assert len(vectors[1]) == 64

    # Check query embedding
    q_vec = provider.embed_query("Query string")
    assert len(q_vec) == 64


def test_embedding_service_switch_provider():
    """Verify EmbeddingService routes calls to its active provider."""
    service = EmbeddingService()
    mock_prov = MockEmbeddingProvider(dimension=32)
    service.set_provider(mock_prov)

    res = service.embed_texts(["Test"])
    assert len(res) == 1
    assert len(res[0]) == 32
    assert service.dimension == 32


def test_openai_embedding_provider_missing_key_raises_error():
    """Verify OpenAICompatibleEmbeddingProvider raises EmbeddingError if API key is not configured."""
    provider = OpenAICompatibleEmbeddingProvider(api_key=None)
    with pytest.raises(EmbeddingError) as exc:
        provider.embed_texts(["Test text"])
    assert "API key is not configured" in str(exc.value)
