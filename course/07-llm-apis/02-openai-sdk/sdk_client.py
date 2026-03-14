"""A small, configurable wrapper around the OpenAI Python SDK (1.x/2.x client API)."""

from __future__ import annotations

import os
from dataclasses import dataclass

import httpx
from openai import OpenAI


@dataclass(frozen=True)
class Answer:
    text: str
    total_tokens: int
    model: str


def make_client(http_client: httpx.Client | None = None, max_retries: int = 2) -> OpenAI:
    """Read key and base URL from the environment; never hard-code them."""
    return OpenAI(
        api_key=os.environ["OPENAI_API_KEY"],
        base_url=os.environ.get("OPENAI_BASE_URL"),
        http_client=http_client,
        max_retries=max_retries,
        timeout=30.0,
    )


def ask(client: OpenAI, prompt: str, system: str | None = None, temperature: float = 0.2) -> Answer:
    model = os.environ.get("LLM_MODEL", "demo-model")
    messages: list[dict[str, str]] = [{"role": "system", "content": system}] if system else []
    messages.append({"role": "user", "content": prompt})
    response = client.chat.completions.create(
        model=model,
        messages=messages,  # type: ignore[arg-type]
        temperature=temperature,
    )
    usage = response.usage
    return Answer(
        response.choices[0].message.content or "",
        usage.total_tokens if usage else 0,
        response.model,
    )
