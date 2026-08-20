"""Base Tool abstractions and schema definitions."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class ToolDefinition:
    """JSON-schema metadata for a tool."""

    name: str
    description: str
    parameters: dict[str, Any]

    def to_openai_dict(self) -> dict[str, Any]:
        """Convert to standard OpenAI / Ollama tool definition format."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }


class BaseTool(ABC):
    """Abstract class for executable tools."""

    @property
    @abstractmethod
    def definition(self) -> ToolDefinition:
        """Return the tool schema definition."""
        pass

    @abstractmethod
    def execute(self, **kwargs: Any) -> dict[str, Any]:
        """Execute the tool with validated kwargs and return a dictionary result."""
        pass
