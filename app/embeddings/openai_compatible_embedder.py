"""OpenAI-compatible Embedding client."""

import httpx
from app.embeddings.base import EmbeddingProvider
from app.core.errors import LLMProviderError
from app.core.logging import get_logger

logger = get_logger(__name__)


class OpenAICompatibleEmbedder(EmbeddingProvider):
    """Generates embeddings via OpenAI-compatible endpoints."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434/v1",
        model: str = "nomic-embed-text",
        api_key: str = "ollama",
        timeout: float = 30.0,
    ):
        clean_url = base_url.rstrip("/")
        if not clean_url.endswith("/embeddings"):
            clean_url = f"{clean_url}/embeddings"
        self.endpoint_url = clean_url
        self.model = model
        self.api_key = api_key
        self.timeout = timeout

    def embed(self, text: str) -> list[float]:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(
                    self.endpoint_url,
                    headers=headers,
                    json={"input": text, "model": self.model},
                )
                if response.status_code != 200:
                    raise LLMProviderError(
                        "openai_compatible_embedder",
                        f"HTTP {response.status_code}: {response.text}",
                    )
                data = response.json()
                data_list = data.get("data", [])
                if not data_list or "embedding" not in data_list[0]:
                    raise LLMProviderError(
                        "openai_compatible_embedder",
                        "Malformed response structure: missing 'data[0].embedding'",
                    )
                return [float(x) for x in data_list[0]["embedding"]]
        except httpx.RequestError as e:
            logger.error(f"Failed to connect to OpenAI compatible embedder at {self.endpoint_url}: {e}")
            raise LLMProviderError(
                "openai_compatible_embedder",
                f"Connection failed: {str(e)}",
            ) from e
