"""Search Policy Tool."""

from typing import Any
from app.tools.base import BaseTool, ToolDefinition
from app.knowledge.retriever import KnowledgeRetriever
from app.core.logging import get_logger

logger = get_logger(__name__)


class SearchPolicyTool(BaseTool):
    """Searches company policy markdown documents using vector retrieval."""

    def __init__(self, retriever: KnowledgeRetriever):
        self.retriever = retriever

    @property
    def definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="search_policy",
            description="Searches store policy documents regarding refunds, shipping, delivery, privacy, or support.",
            parameters={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query regarding store policies (e.g. 'refund policy', 'shipping timeframe').",
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Number of top chunks to return. Defaults to 3.",
                        "default": 3,
                    },
                },
                "required": ["query"],
            },
        )

    def execute(self, query: str, top_k: int = 3, **kwargs: Any) -> dict[str, Any]:
        """Execute knowledge retrieval."""
        logger.info(f"Executing search_policy for query: '{query}', top_k={top_k}")
        results = self.retriever.search(query=query, top_k=top_k)
        return {
            "results": [r.to_dict() for r in results],
            "total_found": len(results),
        }
