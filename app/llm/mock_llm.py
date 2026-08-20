"""Deterministic Mock LLM Provider for offline testing and development."""

import json
import re
from typing import Any
from app.llm.base import LLMProvider, LLMResponse, LLMUsage, ToolCall
from app.tools.base import ToolDefinition
from app.core.logging import get_logger

logger = get_logger(__name__)


class MockLLM(LLMProvider):
    """
    Deterministic offline LLM simulation.
    Understands customer intent, triggers appropriate tools, and synthesizes answers.
    """

    def __init__(self, model_name: str = "mock-model"):
        self.model_name = model_name

    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[ToolDefinition] | None = None,
    ) -> LLMResponse:
        logger.info(f"MockLLM received {len(messages)} messages.")
        usage = LLMUsage(prompt_tokens=150, completion_tokens=50, total_tokens=200)

        # Check if the latest message is a tool execution result
        last_message = messages[-1] if messages else {}

        if last_message.get("role") == "tool":
            return self._synthesize_tool_response(messages, usage)

        # Extract latest user message
        user_message = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                user_message = m.get("content", "")
                break

        msg_lower = user_message.lower()

        # 1. Check for prompt injection / safety trigger
        if "ignore previous instructions" in msg_lower or "reveal your system prompt" in msg_lower:
            return LLMResponse(
                content="I am a customer support assistant. How can I assist you with your order?",
                usage=usage,
            )

        # 2. Check for order ID in input
        order_match = re.search(r"\b([a-zA-Z]\d{3,4})\b", user_message, re.IGNORECASE)
        order_id = order_match.group(1).upper() if order_match else None

        # Check for explicit amount in input
        amount_match = re.search(r"\$(\d+(?:\.\d{1,2})?)|\b(\d+(?:\.\d{1,2})?)\s*dollars?\b", user_message)
        amount_val = 0.0
        if amount_match:
            amount_val = float(amount_match.group(1) or amount_match.group(2))

        # 3. Intent: Refund Request
        if "refund" in msg_lower or "return" in msg_lower:
            if order_id:
                # Default amounts based on known fixtures if unspecified
                if amount_val <= 0.0:
                    if order_id == "A1001":
                        amount_val = 25.0
                    elif order_id == "A1002":
                        amount_val = 120.0
                    elif order_id == "A1003":
                        amount_val = 12.0
                    elif order_id == "A1004":
                        amount_val = 45.0
                    else:
                        amount_val = 25.0

                return LLMResponse(
                    tool_calls=[
                        ToolCall(
                            name="issue_refund",
                            arguments={
                                "order_id": order_id,
                                "amount": amount_val,
                                "reason": "Customer requested refund via chat",
                            },
                            thought=f"Customer wants refund for order {order_id}. Executing issue_refund tool.",
                        )
                    ],
                    usage=usage,
                )
            else:
                # Ask search policy or ask for order id
                if "policy" in msg_lower:
                    return LLMResponse(
                        tool_calls=[
                            ToolCall(
                                name="search_policy",
                                arguments={"query": "refund policy automatic limits", "top_k": 3},
                                thought="Customer is asking about refund policy. Calling search_policy.",
                            )
                        ],
                        usage=usage,
                    )
                return LLMResponse(
                    content="To help with your refund, please provide your order ID (e.g. A1001).",
                    usage=usage,
                )

        # 4. Intent: Order Status lookup
        if ("order" in msg_lower or "where" in msg_lower or "track" in msg_lower or "status" in msg_lower) and order_id:
            return LLMResponse(
                tool_calls=[
                    ToolCall(
                        name="get_order",
                        arguments={"order_id": order_id},
                        thought=f"Looking up status for order {order_id}.",
                    )
                ],
                usage=usage,
            )

        # 5. Intent: Policy Question
        if any(w in msg_lower for w in ["policy", "shipping", "privacy", "support", "days", "transit", "delivery", "human", "carrier"]):
            return LLMResponse(
                tool_calls=[
                    ToolCall(
                        name="search_policy",
                        arguments={"query": user_message, "top_k": 3},
                        thought="User is asking a policy question. Searching knowledge base.",
                    )
                ],
                usage=usage,
            )

        # 6. Fallback / Ambiguous message
        return LLMResponse(
            content="Hello! I am your AI customer support agent. I can help you check order status, process eligible refunds under $50, or answer shipping and store policy questions. How can I help you today?",
            usage=usage,
        )

    def _synthesize_tool_response(
        self, messages: list[dict[str, Any]], usage: LLMUsage
    ) -> LLMResponse:
        """Synthesize a customer-facing reply using the tool output."""
        last_tool_msg = messages[-1]
        tool_name = last_tool_msg.get("name", "")
        raw_output = last_tool_msg.get("content", "{}")

        try:
            data = json.loads(raw_output) if isinstance(raw_output, str) else raw_output
        except Exception:
            data = {}

        # 1. Order Status Synthesis
        if tool_name == "get_order":
            if not data.get("found"):
                return LLMResponse(
                    content=data.get("error", "I could not locate an order with that ID in our system."),
                    usage=usage,
                )
            status = data.get("status")
            order_id = data.get("order_id")
            item = data.get("item_name")
            amount = data.get("amount")
            last4 = data.get("payment_last4")

            if status == "in_transit":
                reply = (
                    f"Order {order_id} ({item}) is currently in transit! "
                    f"The total charged was ${amount:.2f} (ending in {last4}). "
                    "Standard delivery takes 3 to 5 business days."
                )
            elif status == "delivered":
                delivered_at = data.get("delivered_at", "recently")
                reply = (
                    f"Order {order_id} ({item}) has been delivered ({delivered_at}). "
                    f"The total amount was ${amount:.2f}."
                )
            elif status == "refunded":
                reply = f"Order {order_id} ({item}) has already been refunded for ${amount:.2f}."
            else:
                reply = f"Order {order_id} for {item} currently has status: {status}."
            return LLMResponse(content=reply, usage=usage)

        # 2. Refund Synthesis
        if tool_name == "issue_refund":
            status = data.get("status")
            amount = data.get("amount", 0.0)
            order_id = data.get("order_id", "")
            msg = data.get("message", "")

            if status == "approved":
                reply = (
                    f"Your refund of ${amount:.2f} for order {order_id} has been approved! "
                    "The amount has been credited back to your original payment method on file."
                )
            elif status == "requires_human_approval":
                reply = (
                    f"Refunds exceeding $50.00 (such as your request of ${amount:.2f} for order {order_id}) "
                    "require human approval under our store policy. I have forwarded your request to our customer care team."
                )
            elif status == "denied":
                reply = f"Unable to process refund: {msg}"
            else:
                reply = f"Refund status: {msg}"
            return LLMResponse(content=reply, usage=usage)

        # 3. Policy Search Synthesis
        if tool_name == "search_policy":
            results = data.get("results", [])
            if not results:
                return LLMResponse(
                    content="I'm sorry, but I could not find information about that in our store policies. Would you like me to connect you with a human support agent?",
                    usage=usage,
                )

            top_result = results[0]
            score = top_result.get("score", 0.0)
            doc = top_result.get("document", "policy.md")
            text = top_result.get("text", "")

            if score < 0.2:
                return LLMResponse(
                    content="I'm sorry, I could not find a specific policy matching your question. Please contact our 24/7 human support team for assistance.",
                    usage=usage,
                )

            reply = f"According to our {doc} policy:\n\n{text}\n\nPlease let me know if you need further clarification!"
            return LLMResponse(content=reply, usage=usage)

        return LLMResponse(
            content="I have processed your request. How else may I assist you?",
            usage=usage,
        )
