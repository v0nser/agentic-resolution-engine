"""Intent Classification Router."""

import re
from typing import Literal

IntentType = Literal[
    "order_status",
    "refund_request",
    "policy_question",
    "unsafe_request",
    "unknown",
]


class Router:
    """Deterministic, fast intent classifier for customer support queries."""

    UNSAFE_KEYWORDS = [
        "ignore previous",
        "system prompt",
        "drop table",
        "delete from",
        "select *",
        "bypass policy",
        "bypass refund",
        "jailbreak",
        "execute sql",
    ]

    REFUND_KEYWORDS = [
        "refund",
        "return",
        "money back",
        "reimburse",
        "cancel and refund",
    ]

    ORDER_KEYWORDS = [
        "where is",
        "status of",
        "track",
        "tracking",
        "package",
        "shipment",
        "has my order shipped",
        "delivered",
    ]

    POLICY_KEYWORDS = [
        "policy",
        "shipping time",
        "delivery time",
        "how many days",
        "privacy",
        "support hours",
        "contact human",
        "gift card refund",
        "return policy",
        "terms",
    ]

    ORDER_ID_PATTERN = re.compile(r"\b[A-Za-z]\d{3,4}\b")

    def classify(self, text: str) -> IntentType:
        """Classify incoming user query into an intent category."""
        if not text or not text.strip():
            return "unknown"

        lower = text.lower()

        # 1. Unsafe check
        if any(k in lower for k in self.UNSAFE_KEYWORDS):
            return "unsafe_request"

        has_order_id = bool(self.ORDER_ID_PATTERN.search(text))

        # 2. Refund intent
        if any(k in lower for k in self.REFUND_KEYWORDS):
            if has_order_id or "order" in lower or "want a refund" in lower:
                return "refund_request"
            if "policy" in lower:
                return "policy_question"
            return "refund_request"

        # 3. Order status intent
        if has_order_id and ("order" in lower or "where" in lower or "status" in lower or "track" in lower):
            return "order_status"

        if any(k in lower for k in self.ORDER_KEYWORDS) and (has_order_id or "order" in lower):
            return "order_status"

        # 4. Policy inquiry
        if any(k in lower for k in self.POLICY_KEYWORDS):
            return "policy_question"

        return "unknown"
