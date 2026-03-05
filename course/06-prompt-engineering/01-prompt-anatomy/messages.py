"""Build, validate and trim chat message lists."""

from __future__ import annotations

from typing import Any, Literal, TypedDict

Role = Literal["system", "user", "assistant"]


class Message(TypedDict):
    role: Role
    content: str


def build_messages(system: str | None, history: list[Message], user: str) -> list[Message]:
    messages: list[Message] = [{"role": "system", "content": system}] if system else []
    messages += history
    messages.append({"role": "user", "content": user})
    validate(messages)
    return messages


def validate(messages: list[Message]) -> None:
    if not messages:
        raise ValueError("no messages")
    turns = messages[1:] if messages[0]["role"] == "system" else messages
    if any(m["role"] == "system" for m in turns):
        raise ValueError("system message must come first and only once")
    for i, m in enumerate(turns):
        expected = "user" if i % 2 == 0 else "assistant"
        if m["role"] != expected:
            raise ValueError(f"turn {i} should be {expected}, got {m['role']}")
        if not m["content"].strip():
            raise ValueError(f"turn {i} is empty")
    if not turns or turns[-1]["role"] != "user":
        raise ValueError("the last message must come from the user")


def trim_history(messages: list[Message], max_chars: int) -> list[Message]:
    """Keep the system message and the newest turns that fit, starting on a user turn."""
    system = messages[:1] if messages and messages[0]["role"] == "system" else []
    turns = messages[len(system) :]
    budget = max_chars - sum(len(m["content"]) for m in system)
    kept: list[Message] = []
    for m in reversed(turns):
        if len(m["content"]) > budget:
            break
        kept.insert(0, m)
        budget -= len(m["content"])
    while kept and kept[0]["role"] != "user":
        kept.pop(0)
    if not kept:
        raise ValueError("the latest user message does not fit the budget")
    return system + kept


def to_payload(messages: list[Message], model: str, temperature: float = 0.2) -> dict[str, Any]:
    validate(messages)
    return {"model": model, "messages": [dict(m) for m in messages], "temperature": temperature}
