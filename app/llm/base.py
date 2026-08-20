"""Abstract LLM Provider interface and structured data classes."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import json
import re
from typing import Any
from app.tools.base import ToolDefinition
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ToolCall:
    """Represents a requested tool execution."""

    name: str
    arguments: dict[str, Any]
    id: str = "call_default"
    thought: str | None = None


@dataclass
class LLMUsage:
    """Token consumption telemetry."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


@dataclass
class LLMResponse:
    """Structured response from an LLM provider."""

    content: str | None = None
    tool_calls: list[ToolCall] = field(default_factory=list)
    usage: LLMUsage = field(default_factory=LLMUsage)
    finish_reason: str = "stop"


def parse_tool_call_fallback(content: str) -> list[ToolCall]:
    """
    Fallback parser for models that output JSON or markdown code blocks
    instead of native function calling schema.
    """
    if not content or not content.strip():
        return []

    # 1. Look for ```json ... ``` code blocks
    code_block_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", content, re.DOTALL)
    candidate_json = code_block_match.group(1) if code_block_match else content.strip()

    # 2. Try direct JSON parsing
    try:
        data = json.loads(candidate_json)
        if isinstance(data, dict):
            tool_name = data.get("tool") or data.get("name") or data.get("action")
            args = data.get("arguments") or data.get("args") or {}
            thought = data.get("thought") or data.get("reason")
            if tool_name and isinstance(args, dict):
                return [ToolCall(name=str(tool_name), arguments=args, thought=thought)]
    except json.JSONDecodeError:
        pass

    # 3. Regex fallback for inline tool specifications
    tool_match = re.search(r'["\']tool["\']\s*:\s*["\']([a-zA-Z0-9_]+)["\']', content)
    if tool_match:
        tool_name = tool_match.group(1)
        # Try to find arguments object
        args_match = re.search(r'["\']arguments["\']\s*:\s*(\{.*?\})', content, re.DOTALL)
        args = {}
        if args_match:
            try:
                args = json.loads(args_match.group(1))
            except Exception:
                args = {}
        return [ToolCall(name=tool_name, arguments=args)]

    return []


class LLMProvider(ABC):
    """Abstract interface for chat model providers."""

    @abstractmethod
    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[ToolDefinition] | None = None,
    ) -> LLMResponse:
        """Send chat messages and optional tool definitions to the LLM."""
        pass
