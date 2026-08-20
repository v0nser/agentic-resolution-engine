"""FastAPI Main Application and Dependency Injection Container."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings, Settings
from app.core.logging import configure_logging, get_logger
from app.db.database import Database
from app.db.seed import seed_database
from app.embeddings.base import EmbeddingProvider
from app.embeddings.mock_embedder import MockEmbedder
from app.embeddings.ollama_embedder import OllamaEmbedder
from app.embeddings.openai_compatible_embedder import OpenAICompatibleEmbedder
from app.llm.base import LLMProvider
from app.llm.mock_llm import MockLLM
from app.llm.ollama_llm import OllamaLLM
from app.llm.openai_compatible_llm import OpenAICompatibleLLM
from app.knowledge.retriever import KnowledgeRetriever
from app.memory.semantic_cache import SemanticCache
from app.observability.trace_store import TraceStore
from app.tools.search_policy import SearchPolicyTool
from app.tools.get_order import GetOrderTool
from app.tools.issue_refund import IssueRefundTool
from app.agent.tool_executor import ToolExecutor
from app.agent.orchestrator import AgentOrchestrator
from app.api.routes import router

logger = get_logger(__name__)

# Global container references
_db: Database | None = None
_cache: SemanticCache | None = None
_trace_store: TraceStore | None = None
_orchestrator: AgentOrchestrator | None = None


def create_llm_provider(settings: Settings) -> LLMProvider:
    """Factory for LLM Provider."""
    if settings.LLM_PROVIDER == "ollama":
        return OllamaLLM(
            base_url=settings.LLM_BASE_URL,
            api_key=settings.LLM_API_KEY,
            model=settings.LLM_MODEL,
            temperature=settings.LLM_TEMPERATURE,
            timeout=settings.LLM_TIMEOUT_SECONDS,
            max_tokens=settings.LLM_MAX_TOKENS,
        )
    elif settings.LLM_PROVIDER == "openai_compatible":
        return OpenAICompatibleLLM(
            base_url=settings.LLM_BASE_URL,
            api_key=settings.LLM_API_KEY,
            model=settings.LLM_MODEL,
            temperature=settings.LLM_TEMPERATURE,
            timeout=settings.LLM_TIMEOUT_SECONDS,
            max_tokens=settings.LLM_MAX_TOKENS,
        )
    return MockLLM(model_name="mock-resolution-llm")


def create_embedding_provider(settings: Settings) -> EmbeddingProvider:
    """Factory for Embedding Provider."""
    if settings.EMBEDDING_PROVIDER == "ollama":
        return OllamaEmbedder(
            base_url=settings.EMBEDDING_BASE_URL,
            model=settings.EMBEDDING_MODEL,
            timeout=settings.EMBEDDING_TIMEOUT_SECONDS,
        )
    elif settings.EMBEDDING_PROVIDER == "openai_compatible":
        return OpenAICompatibleEmbedder(
            base_url=settings.EMBEDDING_BASE_URL,
            model=settings.EMBEDDING_MODEL,
            timeout=settings.EMBEDDING_TIMEOUT_SECONDS,
        )
    return MockEmbedder()


def initialize_app_components() -> None:
    """Initialize singleton infrastructure and agent orchestrator."""
    global _db, _cache, _trace_store, _orchestrator

    configure_logging()
    settings = get_settings()

    _db = Database(db_path=settings.DATABASE_PATH)
    seed_database(_db)

    _cache = SemanticCache(threshold=settings.CACHE_SIMILARITY_THRESHOLD)
    _trace_store = TraceStore(trace_file_path=settings.TRACE_PATH)

    embedder = create_embedding_provider(settings)
    llm = create_llm_provider(settings)

    retriever = KnowledgeRetriever(embedder=embedder, kb_dir=settings.KNOWLEDGE_BASE_DIR)

    search_tool = SearchPolicyTool(retriever=retriever)
    order_tool = GetOrderTool(db=_db)
    refund_tool = IssueRefundTool(db=_db)

    tool_executor = ToolExecutor(tools=[search_tool, order_tool, refund_tool])

    _orchestrator = AgentOrchestrator(
        llm=llm,
        embedder=embedder,
        tool_executor=tool_executor,
        db=_db,
        cache=_cache,
        trace_store=_trace_store,
        max_steps=settings.MAX_AGENT_STEPS,
    )

    logger.info(
        f"Agentic Resolution Engine ready (LLM: {settings.LLM_PROVIDER}, Embedder: {settings.EMBEDDING_PROVIDER})"
    )


def get_database() -> Database:
    global _db
    if _db is None:
        initialize_app_components()
    assert _db is not None
    return _db


def get_cache() -> SemanticCache:
    global _cache
    if _cache is None:
        initialize_app_components()
    assert _cache is not None
    return _cache


def get_trace_store() -> TraceStore:
    global _trace_store
    if _trace_store is None:
        initialize_app_components()
    assert _trace_store is not None
    return _trace_store


def get_orchestrator() -> AgentOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        initialize_app_components()
    assert _orchestrator is not None
    return _orchestrator


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan event handler for startup/shutdown."""
    initialize_app_components()
    yield


app = FastAPI(
    title="Agentic Resolution Engine",
    description="Production-grade AI Customer Support Resolution Engine",
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for local dashboards and frontend clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
