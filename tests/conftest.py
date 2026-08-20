"""Pytest fixtures and test environment configuration."""

import os
import tempfile
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from app.db.database import Database
from app.db.seed import seed_database
from app.embeddings.mock_embedder import MockEmbedder
from app.llm.mock_llm import MockLLM
from app.knowledge.retriever import KnowledgeRetriever
from app.tools.search_policy import SearchPolicyTool
from app.tools.get_order import GetOrderTool
from app.tools.issue_refund import IssueRefundTool
from app.agent.tool_executor import ToolExecutor
from app.agent.orchestrator import AgentOrchestrator
from app.memory.semantic_cache import SemanticCache
from app.observability.trace_store import TraceStore
from app.main import app


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test isolation."""
    with tempfile.TemporaryDirectory() as tmp:
        yield Path(tmp)


@pytest.fixture
def test_db(temp_dir):
    """Isolated test database."""
    db_path = str(temp_dir / "test.db")
    db = Database(db_path=db_path)
    seed_database(db)
    return db


@pytest.fixture
def test_cache():
    """Isolated test semantic cache."""
    return SemanticCache(threshold=0.82)


@pytest.fixture
def test_trace_store(temp_dir):
    """Isolated test trace store."""
    trace_path = str(temp_dir / "test_traces.jsonl")
    return TraceStore(trace_file_path=trace_path)


@pytest.fixture
def test_embedder():
    """Deterministic mock embedder."""
    return MockEmbedder()


@pytest.fixture
def test_llm():
    """Deterministic mock LLM."""
    return MockLLM()


@pytest.fixture
def test_retriever(test_embedder):
    """Knowledge retriever using fixture knowledge_base directory."""
    return KnowledgeRetriever(embedder=test_embedder, kb_dir="knowledge_base")


@pytest.fixture
def test_orchestrator(test_db, test_cache, test_trace_store, test_llm, test_embedder, test_retriever):
    """Fully wired test agent orchestrator."""
    search_tool = SearchPolicyTool(retriever=test_retriever)
    order_tool = GetOrderTool(db=test_db)
    refund_tool = IssueRefundTool(db=test_db)

    executor = ToolExecutor(tools=[search_tool, order_tool, refund_tool])

    return AgentOrchestrator(
        llm=test_llm,
        embedder=test_embedder,
        tool_executor=executor,
        db=test_db,
        cache=test_cache,
        trace_store=test_trace_store,
        max_steps=5,
    )


@pytest.fixture
def client():
    """FastAPI Test Client."""
    with TestClient(app) as test_client:
        yield test_client
