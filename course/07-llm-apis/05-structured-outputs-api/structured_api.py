"""Structured Outputs with the OpenAI SDK and Pydantic, including refusals."""

from __future__ import annotations

import copy
from typing import Any, Literal

from openai import OpenAI
from pydantic import BaseModel, Field


class TicketTriage(BaseModel):
    category: Literal["access", "hardware", "software", "billing", "other"]
    priority: Literal["low", "normal", "high"]
    summary: str = Field(description="One sentence summary")
    needs_human: bool


class Refused(Exception):
    pass


def to_strict_schema(model: type[BaseModel]) -> dict[str, Any]:
    """The constraints strict mode needs: all properties required, no extra keys."""
    schema = copy.deepcopy(model.model_json_schema())

    def tighten(node: dict[str, Any]) -> None:
        if node.get("type") == "object":
            node["additionalProperties"] = False
            node["required"] = list(node.get("properties", {}))
            for child in node.get("properties", {}).values():
                tighten(child)

    tighten(schema)
    for definition in schema.get("$defs", {}).values():
        tighten(definition)
    return schema


def triage(client: OpenAI, ticket: str, model: str = "demo-model") -> TicketTriage:
    completion = client.chat.completions.parse(
        model=model,
        messages=[
            {"role": "system", "content": "Triage the IT support ticket."},
            {"role": "user", "content": ticket},
        ],
        response_format=TicketTriage,
    )
    message = completion.choices[0].message
    if message.refusal:
        raise Refused(message.refusal)
    if message.parsed is None:
        raise ValueError("no parsed content")
    return message.parsed
