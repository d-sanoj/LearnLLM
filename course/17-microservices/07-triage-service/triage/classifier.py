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
