from typing import List, Optional
import httpx
from app.rag.embeddings.base import BaseEmbeddingProvider, EmbeddingError
from app.core.config import settings
from app.core.logging import logger


class OpenAICompatibleEmbeddingProvider(BaseEmbeddingProvider):
    """OpenAI-compatible Text Embedding Provider Adapter."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        api_base: Optional[str] = None,
        dimension: Optional[int] = None,
        timeout_seconds: Optional[float] = None,
    ):
        if api_key is not None:
            self.api_key = api_key
        else:
            self.api_key = settings.EMBEDDING_API_KEY
        self.model = model or settings.EMBEDDING_MODEL
        self.api_base = (api_base or settings.EMBEDDING_API_BASE).rstrip("/")
        self._dimension = dimension or settings.EMBEDDING_DIMENSION
        self.timeout_seconds = timeout_seconds or settings.EMBEDDING_TIMEOUT_SECONDS

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []

        if not self.api_key:
            raise EmbeddingError(
                "Embedding API key is not configured. Please set EMBEDDING_API_KEY or AI_API_KEY in your environment."
            )

        url = f"{self.api_base}/embeddings"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "input": texts,
        }

        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.post(url, json=payload, headers=headers)

            if response.status_code != 200:
                logger.error(
                    "Embedding API error HTTP %d: %s",
                    response.status_code,
                    response.text[:200],
                )
                raise EmbeddingError(f"Embedding provider returned HTTP error {response.status_code}.")

            data = response.json()
            items = data.get("data", [])
            if not items or not isinstance(items, list):
                raise EmbeddingError("Embedding provider returned invalid response structure.")

            # Sort by index if present to maintain original ordering
            sorted_items = sorted(items, key=lambda x: x.get("index", 0))
            vectors = [item.get("embedding", []) for item in sorted_items]

            if len(vectors) != len(texts):
                raise EmbeddingError(f"Expected {len(texts)} embeddings, received {len(vectors)}.")

            return vectors

        except httpx.TimeoutException as exc:
            logger.warning("Embedding request timed out: %s", exc)
            raise EmbeddingError(f"Embedding request timed out after {self.timeout_seconds} seconds.", status_code=504) from exc
        except httpx.RequestError as exc:
            logger.error("Failed to connect to embedding provider: %s", exc)
            raise EmbeddingError(f"Could not connect to embedding provider at {self.api_base}.") from exc
        except EmbeddingError:
            raise
        except Exception as exc:
            logger.error("Unexpected error during embedding generation: %s", exc)
            raise EmbeddingError("An unexpected error occurred during embedding generation.") from exc
