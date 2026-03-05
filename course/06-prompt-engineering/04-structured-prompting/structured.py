"""Ask for JSON, parse defensively, and repair invalid output with bounded retries."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

LLM = Callable[[list[dict[str, str]]], str]
FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL)


class TicketFields(BaseModel):
    summary: str = Field(min_length=5, max_length=120)
    category: Literal["access", "hardware", "software", "billing", "other"]
    priority: Literal["low", "normal", "high"]


class ExtractionFailed(Exception):
    pass


def schema_prompt(text: str) -> list[dict[str, str]]:
    schema = json.dumps(TicketFields.model_json_schema(), indent=2)
    system = f"Extract ticket fields. Reply with one JSON object matching this JSON Schema and nothing else:\n{schema}"
    return [{"role": "system", "content": system}, {"role": "user", "content": text}]


def extract_json(raw: str) -> str:
    fenced = FENCE_RE.search(raw)
    candidate = fenced.group(1) if fenced else raw
    start, end = candidate.find("{"), candidate.rfind("}")
    if start == -1 or end < start:
        raise ValueError("no JSON object found")
    return candidate[start : end + 1]


def extract_with_retry(llm: LLM, text: str, attempts: int = 3) -> TicketFields:
    messages = schema_prompt(text)
    last_error = ""
    for _ in range(attempts):
        raw = llm(messages)
        try:
            return TicketFields.model_validate_json(extract_json(raw))
        except (ValueError, ValidationError) as exc:
            last_error = str(exc)
            messages = [
                *messages,
                {"role": "assistant", "content": raw},
                {
                    "role": "user",
                    "content": f"That was invalid: {last_error}\nReply with corrected JSON only.",
                },
            ]
    raise ExtractionFailed(last_error)
