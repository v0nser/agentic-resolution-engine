"""OpenAI-compatible LLM Provider (vLLM, llama.cpp, OpenAI, Groq, etc.)."""

import json
from typing import Any
import httpx
from app.llm.base import LLMProvider, LLMResponse, LLMUsage, ToolCall, parse_tool_call_fallback
from app.tools.base import ToolDefinition
from app.core.errors import LLMProviderError
from app.core.logging import get_logger

logger = get_logger(__name__)


class OpenAICompatibleLLM(LLMProvider):
    """
    Client for any OpenAI-compatible completions API endpoint.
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
        if not self.api_key:
            raise LLMProviderError("openai_compatible", "API key is missing or empty.")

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
                        "openai_compatible",
                        f"HTTP {response.status_code}: {response.text}",
                    )

                data = response.json()
                choices = data.get("choices", [])
                if not choices:
                    return LLMResponse(content="No response received from endpoint.")

                choice = choices[0]
                message = choice.get("message", {})
                content = message.get("content")
                tool_calls_data = message.get("tool_calls", [])

                parsed_tool_calls: list[ToolCall] = []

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
                                id=tc.get("id", "call_openai"),
                            )
                        )

                if not parsed_tool_calls and content and tools:
                    parsed_tool_calls = parse_tool_call_fallback(content)
                    if parsed_tool_calls:
                        content = None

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
            logger.error(f"Failed to reach OpenAI compatible endpoint at {self.endpoint_url}: {e}")
            raise LLMProviderError(
                "openai_compatible",
                f"Connection error to {self.endpoint_url}: {str(e)}",
            ) from e
