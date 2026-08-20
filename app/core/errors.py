"""Typed domain exceptions for Resolution Engine."""


class ResolutionEngineError(Exception):
    """Base exception for Resolution Engine."""


class GuardrailViolationError(ResolutionEngineError):
    """Raised when an input or output guardrail policy is violated."""

    def __init__(self, reason: str, details: str | None = None):
        super().__init__(f"Guardrail violation: {reason}")
        self.reason = reason
        self.details = details


class ToolExecutionError(ResolutionEngineError):
    """Raised when tool execution fails unexpectedly."""

    def __init__(self, tool_name: str, message: str):
        super().__init__(f"Tool {tool_name} error: {message}")
        self.tool_name = tool_name
        self.message = message


class LLMProviderError(ResolutionEngineError):
    """Raised when LLM invocation fails or is unreachable."""

    def __init__(self, provider: str, message: str):
        super().__init__(f"LLM Provider [{provider}] error: {message}")
        self.provider = provider
        self.message = message


class KnowledgeRetrievalError(ResolutionEngineError):
    """Raised when knowledge base loading or retrieval fails."""
