"""Pydantic v2 Request and Response Schemas."""

from typing import Any
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = "ok"
    llm_provider: str
    embedding_provider: str
    cache_enabled: bool = True
    active_model: str = "default"


class ChatRequest(BaseModel):
    """Incoming user support message."""

    session_id: str = Field(default="default_session", description="Session identifier")
    user_id: str = Field(default="anonymous", description="Unique user identifier")
    message: str = Field(..., description="User message content", min_length=1)


class ChatResponse(BaseModel):
    """Resolution engine response payload."""

    trace_id: str
    session_id: str
    reply: str
    blocked: bool = False
    block_reason: str | None = None
    cache_hit: bool = False
    intent: str
    tools_called: list[str] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)
    action_taken: str | None = None
    latency_ms: float
    estimated_cost_usd: float


class AdminResetResponse(BaseModel):
    """Response payload for admin reset."""

    status: str = "ok"
    message: str
