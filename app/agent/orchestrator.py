"""Agent Orchestrator coordinating guardrails, semantic cache, LLM loop, and tools."""

import json
from typing import Any
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.router import Router
from app.agent.tool_executor import ToolExecutor
from app.core.tracing import RequestTrace
from app.core.logging import get_logger
from app.db.database import Database
from app.db.queries import insert_audit_log
from app.embeddings.base import EmbeddingProvider
from app.guardrails.input_guardrail import InputGuardrail
from app.guardrails.output_guardrail import OutputGuardrail
from app.guardrails.pii import redact_pii
from app.llm.base import LLMProvider
from app.memory.semantic_cache import SemanticCache
from app.observability.trace_store import TraceStore

logger = get_logger(__name__)


class AgentOrchestrator:
    """End-to-end customer support agent orchestrator."""

    def __init__(
        self,
        llm: LLMProvider,
        embedder: EmbeddingProvider,
        tool_executor: ToolExecutor,
        db: Database,
        cache: SemanticCache,
        trace_store: TraceStore,
        max_steps: int = 5,
    ):
        self.llm = llm
        self.embedder = embedder
        self.tool_executor = tool_executor
        self.db = db
        self.cache = cache
        self.trace_store = trace_store
        self.max_steps = max_steps

        self.router = Router()
        self.input_guardrail = InputGuardrail()
        self.output_guardrail = OutputGuardrail()

    def process_message(
        self,
        message: str,
        user_id: str = "anonymous",
        session_id: str = "default_session",
    ) -> dict[str, Any]:
        """
        Execute full resolution engine pipeline.
        """
        trace = RequestTrace(
            session_id=session_id,
            user_id=user_id,
            raw_input=message,
        )

        # 1. PII Redaction
        redacted_input, was_redacted = redact_pii(message)
        trace.redacted_input = redacted_input
        trace.pii_redacted = was_redacted

        # 2. Input Guardrail Check
        guard_result = self.input_guardrail.check(redacted_input)
        trace.input_guardrail_result = guard_result.to_dict()

        if guard_result.blocked:
            trace.blocked = True
            trace.block_reason = guard_result.reason
            trace.intent = "unsafe_request"
            trace.final_reply = (
                "I cannot process this request because it violates safety guidelines or store policies."
            )
            trace.finalize()
            self.trace_store.save_trace(trace)

            insert_audit_log(
                self.db,
                trace_id=trace.trace_id,
                user_id=user_id,
                action="blocked_request",
                input_summary=redacted_input,
                output_summary=f"Blocked: {guard_result.reason}",
                blocked=True,
            )

            return self._build_response(trace)

        # 3. Intent Classification
        intent = self.router.classify(redacted_input)
        trace.intent = intent

        # 4. Generate Embedding & Check Semantic Cache
        query_embedding = self.embedder.embed(redacted_input)
        cached_entry, sim_score = self.cache.get(redacted_input, query_embedding)

        if cached_entry:
            trace.cache_hit = True
            trace.final_reply = cached_entry.reply
            trace.intent = cached_entry.intent
            trace.tool_calls = list(cached_entry.tools_called)
            trace.sources = list(cached_entry.sources)
            trace.finalize()
            self.trace_store.save_trace(trace)

            insert_audit_log(
                self.db,
                trace_id=trace.trace_id,
                user_id=user_id,
                action="cache_hit",
                input_summary=redacted_input,
                output_summary=f"Cached reply ({sim_score:.2f})",
                blocked=False,
            )

            return self._build_response(trace)

        # 5. Build Agent Message History
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": redacted_input},
        ]

        candidate_reply = ""
        current_step = 0

        # 6. Agent Tool Loop
        while current_step < self.max_steps:
            current_step += 1
            llm_resp = self.llm.chat(messages, tools=self.tool_executor.definitions)

            # Accumulate token metrics
            trace.prompt_tokens += llm_resp.usage.prompt_tokens
            trace.completion_tokens += llm_resp.usage.completion_tokens
            trace.total_tokens += llm_resp.usage.total_tokens

            # If no tool calls, model provided final text
            if not llm_resp.tool_calls:
                candidate_reply = llm_resp.content or "How else may I assist you?"
                break

            # Execute tool calls
            for tool_call in llm_resp.tool_calls:
                result = self.tool_executor.execute(
                    tool_name=tool_call.name,
                    arguments=tool_call.arguments,
                    trace_id=trace.trace_id,
                    user_id=user_id,
                )

                # Track sources if search_policy was called
                if tool_call.name == "search_policy" and "results" in result:
                    for r in result["results"]:
                        doc = r.get("document")
                        if doc and doc not in trace.sources:
                            trace.sources.append(doc)

                # Track refund actions
                if tool_call.name == "issue_refund":
                    trace.action_taken = f"refund_{result.get('status', 'unknown')}"

                trace.add_step(
                    step_number=current_step,
                    thought=tool_call.thought,
                    tool=tool_call.name,
                    tool_input=tool_call.arguments,
                    tool_output=result,
                )

                # Append assistant tool call and tool response to history
                messages.append(
                    {
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [
                            {
                                "id": tool_call.id,
                                "type": "function",
                                "function": {
                                    "name": tool_call.name,
                                    "arguments": json.dumps(tool_call.arguments),
                                },
                            }
                        ],
                    }
                )
                messages.append(
                    {
                        "role": "tool",
                        "name": tool_call.name,
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result),
                    }
                )

        if not candidate_reply and current_step >= self.max_steps:
            candidate_reply = "I've reviewed your request with our tools and reached the step limit. Please let me know if you need further assistance."

        # 7. Output Guardrail Validation
        out_guard = self.output_guardrail.check(
            reply=candidate_reply, action_taken=trace.action_taken
        )
        trace.output_guardrail_result = out_guard.to_dict()
        trace.final_reply = out_guard.sanitized_text

        # 8. Store in Semantic Cache if eligible
        self.cache.set(
            query=redacted_input,
            embedding=query_embedding,
            reply=trace.final_reply,
            intent=trace.intent,
            tools_called=trace.tool_calls,
            sources=trace.sources,
            blocked=trace.blocked,
            action_taken=trace.action_taken,
        )

        # 9. Finalize Trace and Telemetry
        trace.finalize()
        self.trace_store.save_trace(trace)

        # 10. Store Audit Log
        insert_audit_log(
            self.db,
            trace_id=trace.trace_id,
            user_id=user_id,
            action=f"resolution_{trace.intent}",
            input_summary=redacted_input,
            output_summary=trace.final_reply,
            blocked=False,
        )

        return self._build_response(trace)

    def _build_response(self, trace: RequestTrace) -> dict[str, Any]:
        """Format standard API response schema."""
        return {
            "trace_id": trace.trace_id,
            "session_id": trace.session_id,
            "reply": trace.final_reply,
            "blocked": trace.blocked,
            "block_reason": trace.block_reason,
            "cache_hit": trace.cache_hit,
            "intent": trace.intent,
            "tools_called": trace.tool_calls,
            "sources": trace.sources,
            "action_taken": trace.action_taken,
            "latency_ms": trace.latency_ms,
            "estimated_cost_usd": trace.estimated_cost_usd,
        }
