import json

import httpx
import pytest
import respx

from adapters import FakeAdapter
from llm_client import LLMClient, build_client

MESSAGES = [{"role": "system", "content": "Be brief."}, {"role": "user", "content": "Hi"}]


def summarise(client: LLMClient) -> str:
    """Application code depends only on the port."""
    return client.complete(MESSAGES).text


@respx.mock
def test_openai_compatible_adapter_request_and_response():
    route = respx.post("https://gw.example.test/v1/chat/completions").mock(
        return_value=httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": "Hello!"}}],
                "usage": {"prompt_tokens": 5, "completion_tokens": 2},
            },
        )
    )
    client = build_client(
        {
            "provider": "openai-compatible",
            "base_url": "https://gw.example.test/v1/",
            "api_key": "k1",
            "model": "m1",
        }
    )
    result = client.complete(MESSAGES, max_tokens=50)
    sent = json.loads(route.calls[0].request.content)
    assert route.calls[0].request.headers["authorization"] == "Bearer k1"
    assert sent["messages"] == MESSAGES and sent["max_tokens"] == 50
    assert (result.text, result.input_tokens, result.provider) == ("Hello!", 5, "openai-compatible")


@respx.mock
def test_anthropic_adapter_moves_system_prompt_and_joins_blocks():
    route = respx.post("https://api.anthropic.example/v1/messages").mock(
        return_value=httpx.Response(
            200,
            json={
                "content": [{"type": "text", "text": "Hel"}, {"type": "text", "text": "lo"}],
                "usage": {"input_tokens": 7, "output_tokens": 3},
                "stop_reason": "end_turn",
            },
        )
    )
    client = build_client(
        {
            "provider": "anthropic",
            "base_url": "https://api.anthropic.example/v1",
            "api_key": "k2",
            "model": "m2",
        }
    )
    result = client.complete(MESSAGES)
    request = route.calls[0].request
    sent = json.loads(request.content)
    assert (
        request.headers["x-api-key"] == "k2"
        and request.headers["anthropic-version"] == "2023-06-01"
    )
    assert sent["system"] == "Be brief." and sent["messages"] == [{"role": "user", "content": "Hi"}]
    assert (result.text, result.output_tokens) == ("Hello", 3)


def test_fake_adapter_and_factory():
    fake = build_client({"provider": "fake", "reply": "canned"})
    assert summarise(fake) == "canned"
    assert isinstance(fake, FakeAdapter) and fake.calls == [MESSAGES]
    with pytest.raises(ValueError):
        build_client({"provider": "carrier-pigeon"})
