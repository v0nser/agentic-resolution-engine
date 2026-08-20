"""LLM Provider and Tool Call Parser Unit Tests."""

import pytest
from app.llm.mock_llm import MockLLM
from app.llm.ollama_llm import OllamaLLM
from app.llm.openai_compatible_llm import OpenAICompatibleLLM
from app.llm.base import parse_tool_call_fallback
from app.core.errors import LLMProviderError


def test_mock_llm_returns_deterministic_output():
    llm = MockLLM()
    resp = llm.chat([{"role": "user", "content": "Hello there"}])
    assert resp.content is not None
    assert "AI customer support" in resp.content


def test_mock_llm_can_simulate_tool_calls():
    llm = MockLLM()
    resp = llm.chat([{"role": "user", "content": "Where is order A1002?"}])
    assert len(resp.tool_calls) == 1
    assert resp.tool_calls[0].name == "get_order"
    assert resp.tool_calls[0].arguments["order_id"] == "A1002"


def test_ollama_llm_gracefully_handles_unreachable_endpoint():
    llm = OllamaLLM(base_url="http://localhost:99999/v1", timeout=0.1)
    with pytest.raises(LLMProviderError) as exc_info:
        llm.chat([{"role": "user", "content": "test"}])
    assert "ollama_llm" in str(exc_info.value)


def test_openai_compatible_llm_gracefully_handles_missing_api_key():
    llm = OpenAICompatibleLLM(base_url="http://localhost:11434/v1", api_key="")
    with pytest.raises(LLMProviderError) as exc_info:
        llm.chat([{"role": "user", "content": "test"}])
    assert "API key is missing" in str(exc_info.value)


def test_tool_call_parsing_handles_json_content():
    content = '{"thought": "Need to lookup order", "tool": "get_order", "arguments": {"order_id": "A1001"}}'
    parsed = parse_tool_call_fallback(content)
    assert len(parsed) == 1
    assert parsed[0].name == "get_order"
    assert parsed[0].arguments == {"order_id": "A1001"}
    assert parsed[0].thought == "Need to lookup order"


def test_tool_call_parsing_handles_codeblock_markdown():
    content = """
    Here is the requested tool execution:
    ```json
    {
      "tool": "search_policy",
      "arguments": {
        "query": "refund policy"
      }
    }
    ```
    """
    parsed = parse_tool_call_fallback(content)
    assert len(parsed) == 1
    assert parsed[0].name == "search_policy"
    assert parsed[0].arguments == {"query": "refund policy"}


def test_tool_call_parsing_handles_invalid_json_safely():
    invalid_content = "This is a regular conversational response with no tool JSON at all."
    parsed = parse_tool_call_fallback(invalid_content)
    assert parsed == []
