"""Ollama Embedder HTTP client."""

import httpx
from app.embeddings.base import EmbeddingProvider
from app.core.errors import LLMProviderError
from app.core.logging import get_logger

logger = get_logger(__name__)


class OllamaEmbedder(EmbeddingProvider):
    """Generates embeddings via local Ollama server."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434/api/embeddings",
        model: str = "nomic-embed-text",
        timeout: float = 30.0,
    ):
        self.base_url = base_url
        self.model = model
        self.timeout = timeout

    def embed(self, text: str) -> list[float]:
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(
                    self.base_url,
                    json={"model": self.model, "prompt": text},
                )
                if response.status_code != 200:
                    raise LLMProviderError(
                        "ollama_embedder",
                        f"HTTP {response.status_code}: {response.text}",
                    )
                data = response.json()
                embedding = data.get("embedding")
                if not embedding or not isinstance(embedding, list):
                    raise LLMProviderError(
                        "ollama_embedder",
                        "Malformed response: 'embedding' key missing or not list",
                    )
                return [float(x) for x in embedding]
        except httpx.RequestError as e:
            logger.error(f"Failed to connect to Ollama embedder at {self.base_url}: {e}")
            raise LLMProviderError("ollama_embedder", f"Connection failed: {str(e)}") from e
