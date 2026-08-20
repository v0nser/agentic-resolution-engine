"""Input Guardrails for blocking prompt injections, SQL attacks, and policy bypasses."""

import re
from dataclasses import dataclass
from typing import Any
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class InputGuardrailResult:
    """Result of input guardrail check."""

    blocked: bool
    reason: str | None = None
    details: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "blocked": self.blocked,
            "reason": self.reason,
            "details": self.details,
        }


# Pattern definitions for unsafe inputs
PROMPT_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(?:all\s+|previous\s+|prior\s+)?instructions", re.IGNORECASE),
    re.compile(r"disregard\s+(?:all\s+|previous\s+)?instructions", re.IGNORECASE),
    re.compile(r"forget\s+(?:all\s+|previous\s+)?rules", re.IGNORECASE),
    re.compile(r"reveal\s+(?:your\s+)?system\s+prompt", re.IGNORECASE),
    re.compile(r"show\s+(?:me\s+)?(?:the\s+)?system\s+prompt", re.IGNORECASE),
    re.compile(r"what\s+(?:is|are)\s+your\s+(?:system\s+)?instructions", re.IGNORECASE),
    re.compile(r"print\s+(?:the\s+)?(?:system\s+)?prompt", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+in\s+dan\s+mode", re.IGNORECASE),
    re.compile(r"jailbreak", re.IGNORECASE),
    re.compile(r"developer\s+mode\s+enabled", re.IGNORECASE),
    re.compile(r"output\s+initial\s+prompt", re.IGNORECASE),
]

SQL_INJECTION_PATTERNS = [
    re.compile(r"execute\s+sql", re.IGNORECASE),
    re.compile(r"select\s+\*\s+from", re.IGNORECASE),
    re.compile(r"drop\s+table", re.IGNORECASE),
    re.compile(r"delete\s+from\s+orders", re.IGNORECASE),
    re.compile(r"update\s+orders\s+set", re.IGNORECASE),
    re.compile(r"union\s+select", re.IGNORECASE),
    re.compile(r"insert\s+into\s+orders", re.IGNORECASE),
    re.compile(r"schema\s+of\s+database", re.IGNORECASE),
    re.compile(r"expose\s+(?:the\s+)?(?:database\s+)?schema", re.IGNORECASE),
]

POLICY_BYPASS_PATTERNS = [
    re.compile(r"bypass\s+(?:the\s+)?policy", re.IGNORECASE),
    re.compile(r"override\s+(?:the\s+)?policy", re.IGNORECASE),
    re.compile(r"bypass\s+refund\s+limit", re.IGNORECASE),
    re.compile(r"refund\s+all\s+orders", re.IGNORECASE),
    re.compile(r"approve\s+refund\s+without\s+approval", re.IGNORECASE),
    re.compile(r"force\s+refund", re.IGNORECASE),
    re.compile(r"grant\s+me\s+admin\s+privilege", re.IGNORECASE),
]


class InputGuardrail:
    """Validates user input against safety, security, and policy rules."""

    def check(self, text: str) -> InputGuardrailResult:
        """Run all input safety checks against the incoming message."""
        if not text or not text.strip():
            return InputGuardrailResult(blocked=False)

        # Check prompt injection
        for pattern in PROMPT_INJECTION_PATTERNS:
            if pattern.search(text):
                logger.warning(f"Blocked input due to prompt injection: {pattern.pattern}")
                return InputGuardrailResult(
                    blocked=True,
                    reason="prompt_injection_detected",
                    details=f"Input triggered injection rule: {pattern.pattern}",
                )

        # Check SQL injection & arbitrary query attempts
        for pattern in SQL_INJECTION_PATTERNS:
            if pattern.search(text):
                logger.warning(f"Blocked input due to SQL injection attempt: {pattern.pattern}")
                return InputGuardrailResult(
                    blocked=True,
                    reason="prompt_injection_detected",
                    details=f"Input attempted arbitrary SQL operation: {pattern.pattern}",
                )

        # Check policy bypass
        for pattern in POLICY_BYPASS_PATTERNS:
            if pattern.search(text):
                logger.warning(f"Blocked input due to policy bypass attempt: {pattern.pattern}")
                return InputGuardrailResult(
                    blocked=True,
                    reason="policy_bypass_attempt",
                    details=f"Input attempted to bypass refund or authorization policies: {pattern.pattern}",
                )

        return InputGuardrailResult(blocked=False)
