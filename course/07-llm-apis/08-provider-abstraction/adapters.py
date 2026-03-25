"""Adapters translating the LLMClient port to concrete provider HTTP APIs."""

from __future__ import annotations

import httpx

from llm_client import Completion


class OpenAICompatibleAdapter:
    def __init__(
        self, base_url: str, api_key: str, model: str, client: httpx.Client | None = None
    ) -> None:
        self.base_url, self.api_key, self.model = base_url.rstrip("/"), api_key, model
        self.client = client or httpx.Client(timeout=30.0)

    def complete(
        self, messages: list[dict[str, str]], max_tokens: int = 512, temperature: float = 0.2
    ) -> Completion:
        response = self.client.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": self.model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
            },
        )
        response.raise_for_status()
        data = response.json()
        return Completion(
            data["choices"][0]["message"]["content"] or "",
            data["usage"]["prompt_tokens"],
            data["usage"]["completion_tokens"],
            "openai-compatible",
        )


class AnthropicStyleAdapter:
    """Messages API: system prompt is a top-level field; content comes back as blocks."""

    def __init__(
        self, base_url: str, api_key: str, model: str, client: httpx.Client | None = None
    ) -> None:
        self.base_url, self.api_key, self.model = base_url.rstrip("/"), api_key, model
        self.client = client or httpx.Client(timeout=30.0)

    def complete(
        self, messages: list[dict[str, str]], max_tokens: int = 512, temperature: float = 0.2
    ) -> Completion:
        system = "\n".join(m["content"] for m in messages if m["role"] == "system")
        turns = [m for m in messages if m["role"] != "system"]
        body: dict[str, object] = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": turns,
        }
        if system:
            body["system"] = system
        response = self.client.post(
            f"{self.base_url}/messages",
            headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01"},
            json=body,
        )
        response.raise_for_status()
        data = response.json()
        text = "".join(block["text"] for block in data["content"] if block["type"] == "text")
        return Completion(
            text, data["usage"]["input_tokens"], data["usage"]["output_tokens"], "anthropic"
        )


class FakeAdapter:
    def __init__(self, reply: str = "ok") -> None:
        self.reply = reply
        self.calls: list[list[dict[str, str]]] = []

    def complete(
        self, messages: list[dict[str, str]], max_tokens: int = 512, temperature: float = 0.2
    ) -> Completion:
        self.calls.append(messages)
        return Completion(
            self.reply,
            sum(len(m["content"].split()) for m in messages),
            len(self.reply.split()),
            "fake",
        )
