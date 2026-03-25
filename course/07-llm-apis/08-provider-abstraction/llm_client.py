"""The LLM port used by the application, plus a configuration-driven factory."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class Completion:
    text: str
    input_tokens: int
    output_tokens: int
    provider: str


class LLMClient(Protocol):
    def complete(
        self, messages: list[dict[str, str]], max_tokens: int = 512, temperature: float = 0.2
    ) -> Completion: ...


def build_client(config: dict[str, Any]) -> LLMClient:
    from adapters import AnthropicStyleAdapter, FakeAdapter, OpenAICompatibleAdapter

    kind = config.get("provider")
    if kind == "openai-compatible":
        return OpenAICompatibleAdapter(config["base_url"], config["api_key"], config["model"])
    if kind == "anthropic":
        return AnthropicStyleAdapter(config["base_url"], config["api_key"], config["model"])
    if kind == "fake":
        return FakeAdapter(config.get("reply", "ok"))
    raise ValueError(f"unknown provider {kind!r}")
