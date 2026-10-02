"""Schema, policy and moderation guardrails for support replies."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field, ValidationError

MAX_REFUND = 100.0
REFUSAL = (
    "I can't help with that here, but I can connect you with a member of our team "
    "who can. Is there anything else about your order I can help with?"
)


class Reply(BaseModel):
    category: Literal["billing", "technical", "shipping", "account", "other"]
    message: str = Field(min_length=1, max_length=1200)
    refund_amount: float = Field(default=0.0, ge=0)


Moderation = Callable[[str], list[str]]


def keyword_moderation(text: str) -> list[str]:
    t = text.lower()
    flags = []
    if re.search(r"\b(kill|hurt) (you|yourself)\b", t):
        flags.append("violence")
    if re.search(r"\b(idiot|stupid customer)\b", t):
        flags.append("harassment")
    return flags


def policy_violations(reply: Reply) -> list[str]:
    reasons = []
    t = reply.message.lower()
    if reply.refund_amount > MAX_REFUND:
        reasons.append(f"refund above {MAX_REFUND:.0f} needs approval")
    if re.search(r"\b(legal advice|you should sue|diagnos)", t):
        reasons.append("legal or medical advice")
    if re.search(r"https?://(internal|admin)\.", t):
        reasons.append("internal URL")
    if re.search(r"\b[\w.+-]+@(?!example\.com)[\w-]+\.[\w.]+\b", t):
        reasons.append("contains a third-party email address")
    if re.search(r"\b(guarantee|promise)\b.*\b(refund|compensation)\b", t):
        reasons.append("unauthorised promise")
    return reasons


@dataclass
class Decision:
    action: Literal["allow", "block", "escalate"]
    reasons: list[str] = field(default_factory=list)
    message: str = ""


def guard(raw: str, moderation: Moderation = keyword_moderation) -> Decision:
    try:
        reply = Reply.model_validate_json(raw)
    except ValidationError as exc:
        return Decision(
            "block",
            [f"schema: {e['loc'][0] if e['loc'] else 'root'}" for e in exc.errors()],
            REFUSAL,
        )
    if flags := moderation(reply.message):
        return Decision("block", [f"moderation: {f}" for f in flags], REFUSAL)
    if reasons := policy_violations(reply):
        if all("approval" in r for r in reasons):
            return Decision("escalate", reasons, "A team member will review your refund shortly.")
        return Decision("block", reasons, REFUSAL)
    return Decision("allow", [], reply.message)


def create_app(generate: Callable[[str], str]) -> FastAPI:
    app = FastAPI()

    @app.post("/reply")
    def reply(ticket: dict[str, str]) -> dict[str, object]:
        d = guard(generate(ticket["text"]))
        return {"action": d.action, "message": d.message, "reasons": d.reasons}

    return app
