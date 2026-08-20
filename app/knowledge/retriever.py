"""Vector Retriever for Knowledge Base Documents."""

from dataclasses import dataclass
from typing import Any
from app.embeddings.base import EmbeddingProvider, cosine_similarity
from app.knowledge.loader import KnowledgeChunk, load_knowledge_chunks
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class SearchResult:
    """Individual chunk search match."""

    document: str
    heading: str
    text: str
    score: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "document": self.document,
            "heading": self.heading,
            "text": self.text,
            "score": round(self.score, 4),
        }


class KnowledgeRetriever:
    """Embeds and retrieves relevant knowledge base markdown chunks."""

    def __init__(self, embedder: EmbeddingProvider, kb_dir: str = "knowledge_base"):
        self.embedder = embedder
        self.kb_dir = kb_dir
        self.chunks: list[KnowledgeChunk] = []
        self._initialize()

    def _initialize(self) -> None:
        """Load chunks and compute embeddings."""
        self.chunks = load_knowledge_chunks(self.kb_dir)
        for chunk in self.chunks:
            chunk.embedding = self.embedder.embed(chunk.text)
        logger.info(f"Retriever initialized with {len(self.chunks)} embedded chunks.")

    def search(self, query: str, top_k: int = 3) -> list[SearchResult]:
        """Search knowledge base for chunks most relevant to query."""
        if not self.chunks:
            return []

        query_embedding = self.embedder.embed(query)
        scored: list[tuple[float, KnowledgeChunk]] = []

        for chunk in self.chunks:
            if chunk.embedding:
                score = cosine_similarity(query_embedding, chunk.embedding)
                scored.append((score, chunk))

        # Sort descending by similarity score
        scored.sort(key=lambda x: x[0], reverse=True)

        results: list[SearchResult] = []
        for score, chunk in scored[:top_k]:
            results.append(
                SearchResult(
                    document=chunk.document,
                    heading=chunk.heading,
                    text=chunk.text,
                    score=score,
                )
            )

        return results
