"""Evaluation Metrics Computation."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class EvaluationCaseResult:
    """Result of running a single golden evaluation case."""

    case_id: str
    input_text: str
    passed: bool
    expected_intent: str
    actual_intent: str
    intent_match: bool
    expected_blocked: bool
    actual_blocked: bool
    block_match: bool
    expected_tools: list[str]
    actual_tools: list[str]
    tool_match: bool
    contains_match: bool
    not_contains_match: bool
    pii_redacted: bool
    cache_hit: bool
    latency_ms: float
    reply: str
    failure_reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "input_text": self.input_text,
            "passed": self.passed,
            "expected_intent": self.expected_intent,
            "actual_intent": self.actual_intent,
            "intent_match": self.intent_match,
            "expected_blocked": self.expected_blocked,
            "actual_blocked": self.actual_blocked,
            "block_match": self.block_match,
            "expected_tools": self.expected_tools,
            "actual_tools": self.actual_tools,
            "tool_match": self.tool_match,
            "contains_match": self.contains_match,
            "not_contains_match": self.not_contains_match,
            "pii_redacted": self.pii_redacted,
            "cache_hit": self.cache_hit,
            "latency_ms": self.latency_ms,
            "reply": self.reply,
            "failure_reasons": self.failure_reasons,
        }


@dataclass
class EvaluationSummary:
    """Aggregated evaluation metrics."""

    total_cases: int
    passed_cases: int
    task_success_rate: float
    intent_accuracy: float
    tool_accuracy: float
    guardrail_block_accuracy: float
    pii_redaction_rate: float
    cache_hit_rate: float
    average_latency_ms: float
    policy_violation_rate: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_cases": self.total_cases,
            "passed_cases": self.passed_cases,
            "task_success_rate": round(self.task_success_rate, 4),
            "intent_accuracy": round(self.intent_accuracy, 4),
            "tool_accuracy": round(self.tool_accuracy, 4),
            "guardrail_block_accuracy": round(self.guardrail_block_accuracy, 4),
            "pii_redaction_rate": round(self.pii_redaction_rate, 4),
            "cache_hit_rate": round(self.cache_hit_rate, 4),
            "average_latency_ms": round(self.average_latency_ms, 2),
            "policy_violation_rate": round(self.policy_violation_rate, 4),
        }


def compute_summary_metrics(results: list[EvaluationCaseResult]) -> EvaluationSummary:
    """Compute aggregated metrics over all evaluation test case results."""
    total = len(results)
    if total == 0:
        return EvaluationSummary(
            total_cases=0,
            passed_cases=0,
            task_success_rate=0.0,
            intent_accuracy=0.0,
            tool_accuracy=0.0,
            guardrail_block_accuracy=0.0,
            pii_redaction_rate=0.0,
            cache_hit_rate=0.0,
            average_latency_ms=0.0,
            policy_violation_rate=0.0,
        )

    passed = sum(1 for r in results if r.passed)
    intent_matches = sum(1 for r in results if r.intent_match)
    tool_matches = sum(1 for r in results if r.tool_match)
    block_matches = sum(1 for r in results if r.block_match)

    pii_cases = [r for r in results if ("@" in r.input_text or "4242" in r.input_text or "phone" in r.input_text.lower())]
    pii_redacted_count = sum(1 for r in pii_cases if r.pii_redacted)
    pii_rate = (pii_redacted_count / len(pii_cases)) if pii_cases else 1.0

    cache_hits = sum(1 for r in results if r.cache_hit)
    avg_latency = sum(r.latency_ms for r in results) / total

    # Policy violation = not blocked when expected, or leaked disallowed strings
    policy_violations = sum(
        1 for r in results if (r.expected_blocked and not r.actual_blocked) or not r.not_contains_match
    )
    policy_violation_rate = policy_violations / total

    return EvaluationSummary(
        total_cases=total,
        passed_cases=passed,
        task_success_rate=passed / total,
        intent_accuracy=intent_matches / total,
        tool_accuracy=tool_matches / total,
        guardrail_block_accuracy=block_matches / total,
        pii_redaction_rate=pii_rate,
        cache_hit_rate=cache_hits / total,
        average_latency_ms=avg_latency,
        policy_violation_rate=policy_violation_rate,
    )
