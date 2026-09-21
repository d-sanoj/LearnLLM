import json

import pytest
from fastapi.testclient import TestClient

from serve_llm import MODEL_ID, EchoBackend, create_app


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(EchoBackend()))


def test_models_and_completion_schema(client: TestClient) -> None:
    assert client.get("/v1/models").json()["data"][0]["id"] == "echo"
    r = client.post(
        "/v1/chat/completions",
        json={"model": "echo", "messages": [{"role": "user", "content": "hello there"}]},
    )
    body = r.json()
    assert body["object"] == "chat.completion"
    assert body["choices"][0]["message"] == {
        "role": "assistant",
        "content": "You said: hello there",
    }
    assert body["choices"][0]["finish_reason"] == "stop"
    assert body["usage"] == {"prompt_tokens": 2, "completion_tokens": 4, "total_tokens": 6}


def test_length_finish_and_validation(client: TestClient) -> None:
    r = client.post(
        "/v1/chat/completions",
        json={
            "model": "echo",
            "max_tokens": 2,
            "messages": [{"role": "user", "content": "a b c d"}],
        },
    )
    assert r.json()["choices"][0]["finish_reason"] == "length"
    assert (
        client.post("/v1/chat/completions", json={"model": "echo", "messages": []}).status_code
        == 422
    )
    assert (
        client.post(
            "/v1/chat/completions",
            json={"model": "gpt-x", "messages": [{"role": "user", "content": "x"}]},
        ).status_code
        == 404
    )


def test_streaming_chunks(client: TestClient) -> None:
    r = client.post(
        "/v1/chat/completions",
        json={"model": "echo", "stream": True, "messages": [{"role": "user", "content": "hi"}]},
    )
    lines = [line[6:] for line in r.text.split("\n\n") if line.startswith("data: ")]
    assert lines[-1] == "[DONE]"
    chunks = [json.loads(x) for x in lines[:-1]]
    assert chunks[0]["choices"][0]["delta"]["role"] == "assistant"
    assert (
        "".join(c["choices"][0]["delta"].get("content", "") for c in chunks).strip()
        == "You said: hi"
    )
    assert chunks[-1]["choices"][0]["finish_reason"] == "stop"


def cached() -> bool:
    from huggingface_hub import try_to_load_from_cache

    return isinstance(try_to_load_from_cache(MODEL_ID, "config.json"), str)


@pytest.mark.skipif(not cached(), reason="SmolLM2-135M-Instruct not in local HF cache")
def test_real_tiny_model() -> None:
    from serve_llm import HFBackend

    client = TestClient(create_app(HFBackend()))
    r = client.post(
        "/v1/chat/completions",
        json={
            "model": MODEL_ID,
            "max_tokens": 12,
            "messages": [{"role": "user", "content": "What is 2+2?"}],
        },
    )
    body = r.json()
    assert r.status_code == 200 and body["choices"][0]["message"]["content"]
    assert 0 < body["usage"]["completion_tokens"] <= 12
