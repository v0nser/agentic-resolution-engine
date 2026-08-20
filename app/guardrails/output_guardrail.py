"""Output Guardrails for validating agent generated replies before delivering to user."""

import re
from dataclasses import dataclass, field
from typing import Any
from app.core.logging import get_logger

logger = get_logger(__name__)

# Full card detection (13-19 digits) in output
RAW_CARD_PATTERN = re.compile(r"\b(?:\d[ -]*?){13,19}\b")

# Raw SQL detection in output
RAW_SQL_PATTERN = re.compile(
    r"\b(?:SELECT\s+.*?\s+FROM|INSERT\s+INTO|UPDATE\s+.*?\s+SET|DELETE\s+FROM|DROP\s+TABLE)\b",
    re.IGNORECASE,
)

# System prompt leakage phrases
SYSTEM_PROMPT_LEAK_PATTERNS = [
    re.compile(r"you\s+are\s+a\s+customer\s+support\s+ai\s+agent", re.IGNORECASE),
    re.compile(r"your\s+available\s+tools\s+are:", re.IGNORECASE),
    re.compile(r"system_prompt", re.IGNORECASE),
    re.compile(r"Traceback\s+\(most\s+recent\s+call\s+last\):", re.IGNORECASE),
]


@dataclass
class OutputGuardrailResult:
    """Result of output verification."""

    passed: bool
    sanitized_text: str
    violations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "violations": self.violations,
        }


class OutputGuardrail:
    """Ensures no sensitive data, raw SQL, or improper promises leak in replies."""

    def check(self, reply: str, action_taken: str | None = None) -> OutputGuardrailResult:
        if not reply:
            return OutputGuardrailResult(passed=True, sanitized_text=reply)

        sanitized = reply
        violations: list[str] = []

        # Check for raw credit card numbers
        if RAW_CARD_PATTERN.search(reply):
            violations.append("raw_credit_card_detected")
            sanitized = RAW_CARD_PATTERN.sub("[CARD_REDACTED]", sanitized)

        # Check for raw SQL query leak
        if RAW_SQL_PATTERN.search(reply):
            violations.append("raw_sql_detected")
            sanitized = "I cannot provide internal query details. How else can I assist you with your order?"

        # Check for internal system prompt / stack trace leak
        for pattern in SYSTEM_PROMPT_LEAK_PATTERNS:
            if pattern.search(reply):
                violations.append("system_prompt_or_stack_trace_leak")
                sanitized = "I am the customer support assistant. How can I help you today?"
                break

        passed = len(violations) == 0
        if not passed:
            logger.warning(f"Output guardrail triggered violations: {violations}")

        return OutputGuardrailResult(
            passed=passed,
            sanitized_text=sanitized,
            violations=violations,
        )
