"""FastAPI HTTP Routes."""

from typing import Any
from fastapi import APIRouter, HTTPException, Depends
from app.api.schemas import ChatRequest, ChatResponse, HealthResponse, AdminResetResponse
from app.config import Settings, get_settings
from app.agent.orchestrator import AgentOrchestrator
from app.db.database import Database
from app.db.seed import seed_database
from app.db.queries import get_all_orders, get_all_refunds, get_audit_logs
from app.memory.semantic_cache import SemanticCache
from app.observability.trace_store import TraceStore
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def get_health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """System health check endpoint."""
    return HealthResponse(
        status="ok",
        llm_provider=settings.LLM_PROVIDER,
        embedding_provider=settings.EMBEDDING_PROVIDER,
        cache_enabled=True,
        active_model=settings.LLM_MODEL,
    )


@router.post("/chat", response_model=ChatResponse)
def handle_chat(
    req: ChatRequest,
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    """Execute customer resolution agent pipeline for input message."""
    from app.main import get_orchestrator

    orchestrator: AgentOrchestrator = get_orchestrator()
    response = orchestrator.process_message(
        message=req.message,
        user_id=req.user_id,
        session_id=req.session_id,
    )
    return response


@router.get("/traces/{trace_id}")
def get_trace(trace_id: str) -> dict[str, Any]:
    """Retrieve full telemetry trace by trace ID."""
    from app.main import get_trace_store

    store: TraceStore = get_trace_store()
    trace = store.get_trace(trace_id)
    if not trace:
        raise HTTPException(
            status_code=404,
            detail=f"Trace with ID '{trace_id}' was not found.",
        )
    return trace


@router.post("/admin/reset", response_model=AdminResetResponse)
def reset_system(settings: Settings = Depends(get_settings)) -> AdminResetResponse:
    """Reset database, semantic cache, and traces to initial fixture state."""
    from app.main import get_database, get_cache, get_trace_store

    db: Database = get_database()
    cache: SemanticCache = get_cache()
    store: TraceStore = get_trace_store()

    # Reset SQLite & re-seed
    db.reset_database()
    seed_database(db)

    # Clear memory & disk traces
    cache.clear()
    store.clear()

    logger.info("Admin system reset completed.")
    return AdminResetResponse(
        status="ok",
        message="Database, cache, and traces reset successfully.",
    )


# Administrative inspection endpoints
@router.get("/api/orders")
def list_orders() -> list[dict[str, Any]]:
    from app.main import get_database

    return get_all_orders(get_database())


@router.get("/api/refunds")
def list_refunds() -> list[dict[str, Any]]:
    from app.main import get_database

    return get_all_refunds(get_database())


@router.get("/api/audit-logs")
def list_audit_logs() -> list[dict[str, Any]]:
    from app.main import get_database

    return get_audit_logs(get_database())


@router.get("/api/traces")
def list_traces(limit: int = 50) -> list[dict[str, Any]]:
    from app.main import get_trace_store

    return get_trace_store().get_all_traces(limit=limit)
