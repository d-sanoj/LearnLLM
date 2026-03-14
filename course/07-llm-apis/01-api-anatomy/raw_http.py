"""Call a chat completions endpoint with raw httpx and map errors precisely."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx


class LLMError(Exception):
    pass


class AuthError(LLMError):
    pass


class BadRequest(LLMError):
    pass


class RateLimited(LLMError):
    def __init__(self, message: str, retry_after: float | None) -> None:
        super().__init__(message)
        self.retry_after = retry_after


class ProviderError(LLMError):
    pass


@dataclass(frozen=True)
class ChatResult:
    text: str
    finish_reason: str
    prompt_tokens: int
    completion_tokens: int


def _message(response: httpx.Response) -> str:
    try:
        return str(response.json()["error"]["message"])
    except (ValueError, KeyError, TypeError):
        return response.text


def chat(
    client: httpx.Client, api_key: str, model: str, messages: list[dict[str, str]], **params: Any
) -> ChatResult:
    response = client.post(
        "/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"model": model, "messages": messages, **params},
    )
    status = response.status_code
    if status in (401, 403):
        raise AuthError(_message(response))
    if status == 429:
        retry_after = response.headers.get("retry-after")
        raise RateLimited(_message(response), float(retry_after) if retry_after else None)
    if 400 <= status < 500:
        raise BadRequest(_message(response))
    if status >= 500:
        raise ProviderError(_message(response))
    data = response.json()
    choice = data["choices"][0]
    return ChatResult(
        text=choice["message"]["content"] or "",
        finish_reason=choice["finish_reason"],
        prompt_tokens=data["usage"]["prompt_tokens"],
        completion_tokens=data["usage"]["completion_tokens"],
    )
