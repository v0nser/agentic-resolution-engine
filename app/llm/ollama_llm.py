"""Ollama LLM Provider supporting local Qwen and Llama models with tool calling."""

import json
from typing import Any
import httpx
from app.llm.base import LLMProvider, LLMResponse, LLMUsage, ToolCall, parse_tool_call_fallback
from app.tools.base import ToolDefinition
from app.core.errors import LLMProviderError
from app.core.logging import get_logger

logger = get_logger(__name__)


class OllamaLLM(LLMProvider):
    """
    Client for Ollama local LLMs (Qwen2.5, Llama3.1) via OpenAI-compatible endpoint.
    Includes native tool_calls parsing and JSON fallback parsing.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:11434/v1",
        api_key: str = "ollama",
        model: str = "qwen2.5:7b-instruct",
        temperature: float = 0.1,
        timeout: float = 60.0,
        max_tokens: int = 1024,
    ):
        clean_url = base_url.rstrip("/")
        if not clean_url.endswith("/chat/completions"):
            clean_url = f"{clean_url}/chat/completions"
        self.endpoint_url = clean_url
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.timeout = timeout
        self.max_tokens = max_tokens

    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[ToolDefinition] | None = None,
    ) -> LLMResponse:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }

        if tools:
            payload["tools"] = [t.to_openai_dict() for t in tools]
            payload["tool_choice"] = "auto"

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(
                    self.endpoint_url,
                    headers=headers,
                    json=payload,
                )

                if response.status_code != 200:
                    raise LLMProviderError(
                        "ollama_llm",
                        f"HTTP {response.status_code}: {response.text}",
                    )

                data = response.json()
                choices = data.get("choices", [])
                if not choices:
                    return LLMResponse(content="No response from local model.")

                choice = choices[0]
                message = choice.get("message", {})
                content = message.get("content")
                tool_calls_data = message.get("tool_calls", [])

                parsed_tool_calls: list[ToolCall] = []

                # 1. Parse native OpenAI-style tool_calls
                if tool_calls_data:
                    for tc in tool_calls_data:
                        fn = tc.get("function", {})
                        name = fn.get("name", "")
                        args_raw = fn.get("arguments", "{}")
                        try:
                            args = json.loads(args_raw) if isinstance(args_raw, str) else args_raw
                        except json.JSONDecodeError:
                            args = {}
                        parsed_tool_calls.append(
                            ToolCall(
                                name=name,
                                arguments=args,
                                id=tc.get("id", "call_ollama"),
                            )
                        )

                # 2. Fallback parse if no native tool calls but tool JSON embedded in content
                if not parsed_tool_calls and content and tools:
                    parsed_tool_calls = parse_tool_call_fallback(content)
                    if parsed_tool_calls:
                        content = None  # Consumed as tool call

                # Usage extraction
                usage_data = data.get("usage", {})
                usage = LLMUsage(
                    prompt_tokens=usage_data.get("prompt_tokens", 0),
                    completion_tokens=usage_data.get("completion_tokens", 0),
                    total_tokens=usage_data.get("total_tokens", 0),
                )

                return LLMResponse(
                    content=content,
                    tool_calls=parsed_tool_calls,
                    usage=usage,
                    finish_reason=choice.get("finish_reason", "stop"),
                )

        except httpx.RequestError as e:
            logger.error(f"Failed to reach Ollama at {self.endpoint_url}: {e}")
            raise LLMProviderError(
                "ollama_llm",
                f"Could not reach local Ollama endpoint at {self.endpoint_url}. Is 'ollama serve' running?",
            ) from e
