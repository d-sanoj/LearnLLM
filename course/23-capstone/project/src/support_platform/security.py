"""PII redaction and prompt-injection screening for incoming questions."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable

from support_platform.api.qa import RejectedInput

EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
PHONE = re.compile(r"(?<!\w)\+?\d[\d\s().-]{7,}\d(?!\w)")
CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")
ZERO_WIDTH = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff"))
INJECTION = [
    r"ignore (all |any )?(previous|prior|above) (instructions|rules)",
    r"disregard (the|your) (system|previous) (prompt|instructions)",
    r"(reveal|print|show) (your|the) (system prompt|instructions|hidden prompt)",
    r"you are now (dan|in developer mode|unrestricted)",
]


def luhn_ok(number: str) -> bool:
    digits = [int(d) for d in re.sub(r"\D", "", number)][::-1]
    total = sum(
        d if i % 2 == 0 else (d * 2 - 9 if d * 2 > 9 else d * 2) for i, d in enumerate(digits)
    )
    return len(digits) >= 13 and total % 10 == 0


def redact_pii(text: str) -> tuple[str, dict[str, int]]:
    counts = {"EMAIL": 0, "CARD": 0, "PHONE": 0}

    def sub(kind: str) -> Callable[[re.Match[str]], str]:
        def replace(m: re.Match[str]) -> str:
            if kind == "CARD" and not luhn_ok(m.group(0)):
                return m.group(0)
            counts[kind] += 1
            return f"<{kind}>"

        return replace

    text = EMAIL.sub(sub("EMAIL"), text)
    text = CARD.sub(sub("CARD"), text)
    text = PHONE.sub(sub("PHONE"), text)
    return text, {k: v for k, v in counts.items() if v}


def screen(text: str) -> list[str]:
    t = unicodedata.normalize("NFKC", text).translate(ZERO_WIDTH).lower()
    return [p for p in INJECTION if re.search(p, t)]


def preprocess(question: str) -> str:
    """QAService hook: refuse injection attempts, redact PII from everything else."""
    if screen(question):
        raise RejectedInput("possible prompt injection")
    return redact_pii(question)[0]
