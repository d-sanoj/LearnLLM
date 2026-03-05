"""Prompt builders and output validators for four common enterprise tasks."""

from __future__ import annotations

import json
import re
from collections.abc import Callable

LABELS = ("access", "hardware", "software", "billing", "other")
LLM = Callable[[str], str]


def classify_prompt(ticket: str) -> str:
    return f"Classify this ticket as one of {', '.join(LABELS)}. Reply with the label only.\n\n<ticket>{ticket}</ticket>"


def check_classification(output: str) -> list[str]:
    return [] if output.strip().lower() in LABELS else [f"label {output.strip()!r} not allowed"]


def extract_prompt(email: str) -> str:
    return (
        'Extract {"order_id", "product", "action"} as JSON. action is one of refund, replace, cancel.\n\n'
        f"<email>{email}</email>"
    )


def check_extraction(output: str, source: str) -> list[str]:
    try:
        data = json.loads(output)
    except json.JSONDecodeError:
        return ["not valid JSON"]
    problems = [f"missing {k}" for k in ("order_id", "product", "action") if k not in data]
    if data.get("action") not in (None, "refund", "replace", "cancel"):
        problems.append("invalid action")
    for key in ("order_id", "product"):
        value = str(data.get(key, ""))
        if value and value.lower() not in source.lower():
            problems.append(f"{key} {value!r} not found in source (possible hallucination)")
    return problems


def summarize_prompt(thread: str, max_words: int = 40) -> str:
    return (
        f"Summarise this ticket thread for the next agent in at most {max_words} words.\n\n{thread}"
    )


def check_summary(output: str, must_mention: list[str], max_words: int = 40) -> list[str]:
    problems = []
    if len(output.split()) > max_words:
        problems.append("too long")
    problems += [
        f"does not mention {term!r}" for term in must_mention if term.lower() not in output.lower()
    ]
    return problems


def rewrite_prompt(notes: str) -> str:
    return f"Rewrite these agent notes as a polite reply to the customer. Keep every {{placeholder}} unchanged.\n\n{notes}"


def check_rewrite(output: str, notes: str) -> list[str]:
    required = set(re.findall(r"\{[a-z_]+\}", notes))
    missing = sorted(required - set(re.findall(r"\{[a-z_]+\}", output)))
    problems = [f"placeholder {p} lost" for p in missing]
    if re.search(r"\b(stupid|obviously|calm down)\b", output, re.IGNORECASE):
        problems.append("impolite wording")
    return problems


def run_classification(llm: LLM, ticket: str) -> tuple[str, list[str]]:
    output = llm(classify_prompt(ticket))
    return output.strip().lower(), check_classification(output)
