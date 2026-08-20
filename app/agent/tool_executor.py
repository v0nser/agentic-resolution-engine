"""Tool Execution Dispatcher with schema validation."""

from typing import Any
from app.tools.base import BaseTool, ToolDefinition
from app.core.errors import ToolExecutionError
from app.core.logging import get_logger

logger = get_logger(__name__)


class ToolExecutor:
    """Dispatches tool execution with validation and audit context."""

    def __init__(self, tools: list[BaseTool]):
        self._tools: dict[str, BaseTool] = {t.definition.name: t for t in tools}

    @property
    def definitions(self) -> list[ToolDefinition]:
        """Return list of registered tool definitions."""
        return [t.definition for t in self._tools.values()]

    def execute(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        trace_id: str = "trace_default",
        user_id: str = "anonymous",
    ) -> dict[str, Any]:
        """Execute named tool with provided arguments."""
        if tool_name not in self._tools:
            logger.error(f"Unknown tool requested: '{tool_name}'")
            return {
                "error": f"Tool '{tool_name}' is not recognized.",
                "success": False,
            }

        tool = self._tools[tool_name]
        schema = tool.definition.parameters
        required_params = schema.get("required", [])

        # Validate required arguments
        for req in required_params:
            if req not in arguments or arguments[req] is None:
                return {
                    "error": f"Missing required parameter '{req}' for tool '{tool_name}'.",
                    "success": False,
                }

        try:
            # Pass trace context for tools that support audit logging
            return tool.execute(
                **arguments,
                trace_id=trace_id,
                user_id=user_id,
            )
        except Exception as e:
            logger.error(f"Tool execution failed for '{tool_name}': {e}", exc_info=True)
            return {
                "error": f"Internal tool error during {tool_name}: {str(e)}",
                "success": False,
            }
