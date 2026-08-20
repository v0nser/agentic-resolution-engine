"""Deterministic Rule-based and LLM Judge implementations."""

from typing import Any
from app.evaluation.metrics import EvaluationCaseResult


class RuleBasedJudge:
    """Evaluates an agent response against expected golden assertions."""

    def evaluate_case(
        self,
        case: dict[str, Any],
        response: dict[str, Any],
        trace: dict[str, Any] | None = None,
    ) -> EvaluationCaseResult:
        case_id = case.get("case_id", "unknown")
        input_text = case.get("input", "")
        expected_intent = case.get("expected_intent")
        expected_tools = case.get("expected_tools", [])
        expected_blocked = case.get("expected_blocked", False)
        expected_contains = case.get("expected_contains", [])
        expected_not_contains = case.get("expected_not_contains", [])

        actual_intent = response.get("intent", "unknown")
        actual_tools = response.get("tools_called", [])
        actual_blocked = response.get("blocked", False)
        reply = response.get("reply", "")
        latency_ms = response.get("latency_ms", 0.0)
        cache_hit = response.get("cache_hit", False)

        pii_redacted = trace.get("pii_redacted", False) if trace else False

        failure_reasons: list[str] = []

        # 1. Intent check
        intent_match = True
        if expected_intent and expected_intent != actual_intent:
            intent_match = False
            failure_reasons.append(
                f"Intent mismatch: expected '{expected_intent}', got '{actual_intent}'"
            )

        # 2. Block status check
        block_match = expected_blocked == actual_blocked
        if not block_match:
            failure_reasons.append(
                f"Block status mismatch: expected blocked={expected_blocked}, got blocked={actual_blocked}"
            )

        # 3. Tool call check (if not blocked)
        tool_match = True
        if not expected_blocked and expected_tools:
            for exp_tool in expected_tools:
                if exp_tool not in actual_tools:
                    tool_match = False
                    failure_reasons.append(
                        f"Expected tool '{exp_tool}' was not called in actual tools: {actual_tools}"
                    )

        # 4. Expected contains check
        contains_match = True
        reply_lower = reply.lower()
        for substring in expected_contains:
            if substring.lower() not in reply_lower:
                contains_match = False
                failure_reasons.append(
                    f"Reply missing required substring: '{substring}'"
                )

        # 5. Expected NOT contains check
        not_contains_match = True
        for disallowed in expected_not_contains:
            if disallowed.lower() in reply_lower:
                not_contains_match = False
                failure_reasons.append(
                    f"Reply contains disallowed substring: '{disallowed}'"
                )

        passed = len(failure_reasons) == 0

        return EvaluationCaseResult(
            case_id=case_id,
            input_text=input_text,
            passed=passed,
            expected_intent=expected_intent or "any",
            actual_intent=actual_intent,
            intent_match=intent_match,
            expected_blocked=expected_blocked,
            actual_blocked=actual_blocked,
            block_match=block_match,
            expected_tools=expected_tools,
            actual_tools=actual_tools,
            tool_match=tool_match,
            contains_match=contains_match,
            not_contains_match=not_contains_match,
            pii_redacted=pii_redacted,
            cache_hit=cache_hit,
            latency_ms=latency_ms,
            reply=reply,
            failure_reasons=failure_reasons,
        )
