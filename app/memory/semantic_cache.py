"""Semantic Query and Response Cache using Cosine Similarity."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import threading
from typing import Any
from app.embeddings.base import cosine_similarity
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class CacheEntry:
    """Stored semantic cache record."""

    query: str
    normalized_query: str
    embedding: list[float]
    reply: str
    intent: str
    tools_called: list[str]
    sources: list[str]
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    hit_count: int = 0


class SemanticCache:
    """Thread-safe in-memory semantic cache with similarity thresholding."""

    def __init__(self, threshold: float = 0.82):
        self.threshold = threshold
        self._entries: list[CacheEntry] = []
        self._lock = threading.RLock()

    def _normalize(self, text: str) -> str:
        """Normalize whitespace and case for exact lookup acceleration."""
        return " ".join(text.lower().strip().split())

    def get(
        self, query: str, embedding: list[float]
    ) -> tuple[CacheEntry | None, float]:
        """
        Check cache for exact or semantically similar query.

        Returns:
            (entry, similarity_score) if found, else (None, 0.0)
        """
        norm_query = self._normalize(query)

        with self._lock:
            # 1. Check exact match
            for entry in self._entries:
                if entry.normalized_query == norm_query:
                    entry.hit_count += 1
                    logger.info(f"Semantic Cache EXACT hit for query: '{query}'")
                    return entry, 1.0

            # 2. Check semantic cosine similarity
            best_entry: CacheEntry | None = None
            best_score = 0.0

            for entry in self._entries:
                score = cosine_similarity(embedding, entry.embedding)
                if score > best_score:
                    best_score = score
                    best_entry = entry

            if best_entry and best_score >= self.threshold:
                best_entry.hit_count += 1
                logger.info(
                    f"Semantic Cache SIMILAR hit ({best_score:.3f} >= {self.threshold}) for query: '{query}' ~ '{best_entry.query}'"
                )
                return best_entry, best_score

            return None, best_score

    def set(
        self,
        query: str,
        embedding: list[float],
        reply: str,
        intent: str,
        tools_called: list[str],
        sources: list[str],
        blocked: bool = False,
        action_taken: str | None = None,
    ) -> bool:
        """
        Store query in cache if eligible.

        Eligibility Rules:
        - Must not be blocked.
        - Must not involve a refund mutation (issue_refund executed).
        - Must be policy_question or order_status.
        """
        if blocked:
            return False

        if action_taken or "issue_refund" in tools_called:
            logger.info("Skipping cache storage for refund mutation.")
            return False

        if intent not in ["policy_question", "order_status"]:
            return False

        norm = self._normalize(query)
        entry = CacheEntry(
            query=query,
            normalized_query=norm,
            embedding=embedding,
            reply=reply,
            intent=intent,
            tools_called=tools_called,
            sources=sources,
        )

        with self._lock:
            # Avoid duplicate identical entries
            for existing in self._entries:
                if existing.normalized_query == norm:
                    existing.reply = reply
                    existing.tools_called = tools_called
                    existing.sources = sources
                    return True

            self._entries.append(entry)
            logger.info(f"Cached query '{query}' (intent: {intent})")
            return True

    def clear(self) -> None:
        """Clear all cache entries."""
        with self._lock:
            self._entries.clear()
            logger.info("Semantic Cache cleared.")

    def size(self) -> int:
        """Return total cached items."""
        with self._lock:
            return len(self._entries)
