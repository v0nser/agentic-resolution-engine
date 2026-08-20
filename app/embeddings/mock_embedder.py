"""Deterministic local mock embedding provider."""

import hashlib
import math
import re
from app.embeddings.base import EmbeddingProvider


class MockEmbedder(EmbeddingProvider):
    """
    Deterministic offline embedder using hash-based feature projection with L2 normalization.
    Captures word tokens, char trigrams, and semantic concepts without external models.
    """

    DIMENSIONS = 128

    # Core concept clusters to ensure semantic similarity in mock mode
    CONCEPT_KEYWORDS = {
        "refund": ["refund", "refunds", "return", "returns", "money back", "reimburse", "reimbursement"],
        "order": ["order", "orders", "package", "tracking", "status", "shipment", "where is", "delivery", "delivered"],
        "shipping": ["shipping", "ship", "transit", "carrier", "delay", "business days", "courier", "postal"],
        "privacy": ["privacy", "data", "confidential", "security", "share", "protection", "gdpr", "third-party"],
        "support": ["support", "agent", "human", "contact", "help", "hours", "assistance", "representative"],
    }

    def _tokenize(self, text: str) -> list[str]:
        cleaned = re.sub(r"[^\w\s]", " ", text.lower())
        tokens = [w for w in cleaned.split() if w]
        # Generate character 3-grams for subword similarity
        trigrams = []
        for word in tokens:
            if len(word) >= 3:
                for i in range(len(word) - 2):
                    trigrams.append(word[i : i + 3])
        return tokens + trigrams

    def embed(self, text: str) -> list[float]:
        """Generate a deterministic 128-dimensional normalized embedding."""
        if not text or not text.strip():
            return [0.0] * self.DIMENSIONS

        vector = [0.0] * self.DIMENSIONS
        tokens = self._tokenize(text)
        text_lower = text.lower()

        # 1. Hashing token features into fixed dimension bins
        for token in tokens:
            h = int(hashlib.sha256(token.encode("utf-8")).hexdigest(), 16)
            idx = h % self.DIMENSIONS
            sign = 1.0 if ((h >> 8) % 2 == 0) else -1.0
            vector[idx] += sign * (1.5 if len(token) > 3 else 1.0)

        # 2. Semantic domain concept boosting for realistic cosine similarity
        for concept_idx, (concept, terms) in enumerate(self.CONCEPT_KEYWORDS.items()):
            for term in terms:
                if term in text_lower:
                    base_slot = (concept_idx * 20) % self.DIMENSIONS
                    for offset in range(10):
                        slot = (base_slot + offset) % self.DIMENSIONS
                        vector[slot] += 3.0

        # 3. L2 Normalize
        norm = math.sqrt(sum(v * v for v in vector))
        if norm > 0.0:
            vector = [v / norm for v in vector]

        return vector
