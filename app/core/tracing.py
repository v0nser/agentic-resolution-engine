"""Trace and telemetry dataclasses for request observability."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import time
from typing import Any
import uuid


@dataclass
class AgentStep:
    """Represents a single step in the agent execution loop."""

    step_number: int
    thought: str | None = None
    tool: str | None = None
    tool_input: dict[str, Any] | None = None
    tool_output: Any | None = None
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


@dataclass
class RequestTrace:
    """Full execution trace for an agent invocation."""

    trace_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str = "default_session"
    user_id: str = "anonymous"
    raw_input: str = ""
    redacted_input: str = ""
    pii_redacted: bool = False
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    start_time: float = field(default_factory=time.perf_counter)

    input_guardrail_result: dict[str, Any] = field(
        default_factory=lambda: {"blocked": False, "reason": None}
    )
    cache_hit: bool = False
    intent: str = "unknown"

    steps: list[dict[str, Any]] = field(default_factory=list)
    tool_calls: list[str] = field(default_factory=list)
    tool_results: list[dict[str, Any]] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    estimated_cost_usd: float = 0.0

    output_guardrail_result: dict[str, Any] = field(
        default_factory=lambda: {"passed": True, "violations": []}
    )
    final_reply: str = ""
    action_taken: str | None = None
    blocked: bool = False
    block_reason: str | None = None
    latency_ms: float = 0.0

    def add_step(
        self,
        step_number: int,
        thought: str | None,
        tool: str | None,
        tool_input: dict[str, Any] | None,
        tool_output: Any | None,
    ) -> None:
        """Record an agent execution step."""
        self.steps.append(
            {
                "step_number": step_number,
                "thought": thought,
                "tool": tool,
                "tool_input": tool_input,
                "tool_output": tool_output,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )
        if tool:
            self.tool_calls.append(tool)
            self.tool_results.append(
                {"tool": tool, "input": tool_input, "output": tool_output}
            )

    def finalize(self) -> None:
        """Finalize timing and metrics."""
        self.latency_ms = round((time.perf_counter() - self.start_time) * 1000, 2)
        # Cost estimate: ~$0.00015 per 1K input tokens, $0.0006 per 1K output tokens (typical small model tier)
        self.estimated_cost_usd = round(
            (self.prompt_tokens * 0.00000015)
            + (self.completion_tokens * 0.0000006),
            6,
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert trace to JSON-serializable dictionary."""
        return {
            "trace_id": self.trace_id,
            "session_id": self.session_id,
            "user_id": self.user_id,
            "timestamp": self.timestamp,
            "redacted_input": self.redacted_input,
            "pii_redacted": self.pii_redacted,
            "input_guardrail_result": self.input_guardrail_result,
            "cache_hit": self.cache_hit,
            "intent": self.intent,
            "steps": self.steps,
            "tool_calls": self.tool_calls,
            "tool_results": self.tool_results,
            "sources": self.sources,
            "llm_usage": {
                "prompt_tokens": self.prompt_tokens,
                "completion_tokens": self.completion_tokens,
                "total_tokens": self.total_tokens,
            },
            "estimated_cost_usd": self.estimated_cost_usd,
            "output_guardrail_result": self.output_guardrail_result,
            "final_reply": self.final_reply,
            "action_taken": self.action_taken,
            "blocked": self.blocked,
            "block_reason": self.block_reason,
            "latency_ms": self.latency_ms,
        }
