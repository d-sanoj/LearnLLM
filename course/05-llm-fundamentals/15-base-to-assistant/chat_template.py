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


def render_llama2(messages: list[Message]) -> str:
    """Llama 2 chat format: the system prompt is folded into the first user turn."""
    _check(messages)
    system = messages[0]["content"] if messages[0]["role"] == "system" else None
    turns = messages[1:] if system is not None else messages
    out = ""
    for i, m in enumerate(turns):
        if m["role"] == "user":
            content = m["content"]
            if i == 0 and system is not None:
                content = f"<<SYS>>\n{system}\n<</SYS>>\n\n{content}"
            out += f"<s>[INST] {content.strip()} [/INST]"
        else:
            out += f" {m['content'].strip()} </s>"
    return out


def render_zephyr(messages: list[Message], add_generation_prompt: bool = False) -> str:
    _check(messages)
    text = "".join(f"<|{m['role']}|>\n{m['content']}</s>\n" for m in messages)
    return text + ("<|assistant|>\n" if add_generation_prompt else "")
