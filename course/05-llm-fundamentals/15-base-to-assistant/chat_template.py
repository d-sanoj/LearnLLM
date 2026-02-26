"""Render chat messages into the text formats used by different model families."""

from __future__ import annotations

from typing import TypedDict


class Message(TypedDict):
    role: str
    content: str


def _check(messages: list[Message]) -> None:
    if not messages:
        raise ValueError("no messages")
    for m in messages:
        if m["role"] not in {"system", "user", "assistant"}:
            raise ValueError(f"unknown role {m['role']!r}")


def render_chatml(messages: list[Message], add_generation_prompt: bool = False) -> str:
    _check(messages)
    text = "".join(f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in messages)
    return text + ("<|im_start|>assistant\n" if add_generation_prompt else "")
