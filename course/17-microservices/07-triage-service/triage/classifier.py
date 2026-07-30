"""Ticket classification through the LLM port, with validation, repair and fallback."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Literal, Protocol

from pydantic import BaseModel, Field, ValidationError

Category = Literal["billing", "bug", "account", "how_to", "other"]
Priority = Literal["low", "normal", "high", "urgent"]
MAX_BODY_CHARS = 2000


@dataclass(frozen=True)
class Completion:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    provider: str = "fake"


class LLMClient(Protocol):
    def complete(
        self, messages: list[dict[str, str]], max_tokens: int = 512, temperature: float = 0.2
    ) -> Completion: ...


class LLMUnavailable(RuntimeError):
    pass


class TriageOut(BaseModel):
    category: Category
    priority: Priority
    summary: str = Field(max_length=280)


FALLBACK = TriageOut(category="other", priority="normal", summary="Needs manual triage")

SYSTEM = (
    "You triage customer support tickets. Reply with JSON only: "
    '{"category": one of billing|bug|account|how_to|other, '
    '"priority": one of low|normal|high|urgent, "summary": one sentence, max 200 characters}.'
)


def build_messages(subject: str, body: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Subject: {subject}\n\n{body[:MAX_BODY_CHARS]}"},
    ]


def parse(text: str) -> TriageOut | None:
    try:
        return TriageOut.model_validate(json.loads(text))
    except (json.JSONDecodeError, ValidationError):
        return None


def classify(llm: LLMClient, subject: str, body: str) -> TriageOut:
    messages = build_messages(subject, body)
    first = llm.complete(messages, max_tokens=200, temperature=0.0).text
    if (out := parse(first)) is not None:
        return out
    repair = messages + [
        {"role": "assistant", "content": first},
        {
            "role": "user",
            "content": "That was not valid. Reply with the JSON object only, using the allowed labels.",
        },
    ]
    return parse(llm.complete(repair, max_tokens=200, temperature=0.0).text) or FALLBACK


class KeywordFakeLLM:
    """Deterministic stand-in for a model: good enough for local runs and tests."""

    RULES: tuple[tuple[str, str], ...] = (
        ("charge", "billing"),
        ("refund", "billing"),
        ("invoice", "billing"),
        ("error", "bug"),
        ("crash", "bug"),
        ("broken", "bug"),
        ("password", "account"),
        ("login", "account"),
        ("how do i", "how_to"),
    )

    def __init__(self) -> None:
        self.calls: list[list[dict[str, str]]] = []

    def complete(
        self, messages: list[dict[str, str]], max_tokens: int = 512, temperature: float = 0.2
    ) -> Completion:
        self.calls.append(messages)
        text = messages[-1]["content"].lower()
        category = next((c for k, c in self.RULES if k in text), "other")
        priority = (
            "urgent"
            if "outage" in text or "down" in text
            else "high"
            if category == "billing"
            else "normal"
        )
        subject = messages[-1]["content"].split("\n", 1)[0].removeprefix("Subject: ")
        return Completion(
            json.dumps({"category": category, "priority": priority, "summary": subject[:200]})
        )


class ScriptedLLM:
    def __init__(self, replies: list[str | Exception]) -> None:
        self.replies = list(replies)

    def complete(
        self, messages: list[dict[str, str]], max_tokens: int = 512, temperature: float = 0.2
    ) -> Completion:
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return Completion(reply)
