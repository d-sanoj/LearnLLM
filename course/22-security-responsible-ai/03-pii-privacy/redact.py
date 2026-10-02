"""PII detection with Presidio recognisers, reversible pseudonymisation and retention."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from presidio_analyzer import Pattern, PatternRecognizer, RecognizerResult
from presidio_analyzer.predefined_recognizers import (
    CreditCardRecognizer,
    EmailRecognizer,
    PhoneRecognizer,
)

RECOGNISERS = [
    EmailRecognizer(),
    CreditCardRecognizer(),
    PhoneRecognizer(),
    PatternRecognizer(
        supported_entity="TICKET_ID", patterns=[Pattern("ticket", r"\bTCK-\d{6}\b", 0.9)]
    ),
    PatternRecognizer(
        supported_entity="UK_POSTCODE",
        patterns=[Pattern("postcode", r"\b[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}\b", 0.6)],
    ),
]
KEEP = {"TICKET_ID"}  # needed for the purpose (routing), not sent as PII


def detect(text: str, min_score: float = 0.4) -> list[RecognizerResult]:
    found: list[RecognizerResult] = []
    for r in RECOGNISERS:
        found += [
            x
            for x in r.analyze(text, r.supported_entities, None)  # type: ignore[arg-type]  # pattern recognisers need no NLP artifacts
            if x.score >= min_score
        ]
    found.sort(key=lambda x: (x.start, -(x.end - x.start), -x.score))
    result: list[RecognizerResult] = []
    for f in found:  # drop overlaps, keep the longest/highest first
        if not result or f.start >= result[-1].end:
            result.append(f)
    return result


@dataclass
class Redacted:
    text: str
    mapping: dict[str, str]  # placeholder -> original; keep in memory only

    def __repr__(self) -> str:  # never print originals in logs
        return f"Redacted(text={self.text!r}, mapping=<{len(self.mapping)} hidden>)"


def pseudonymise(text: str) -> Redacted:
    counts: dict[str, int] = {}
    seen: dict[str, str] = {}
    out, last = [], 0
    for r in detect(text):
        if r.entity_type in KEEP:
            continue
        original = text[r.start : r.end]
        if original not in seen:
            counts[r.entity_type] = counts.get(r.entity_type, 0) + 1
            seen[original] = f"<{r.entity_type}_{counts[r.entity_type]}>"
        out += [text[last : r.start], seen[original]]
        last = r.end
    out.append(text[last:])
    return Redacted("".join(out), {v: k for k, v in seen.items()})


def restore(text: str, mapping: dict[str, str]) -> str:
    for placeholder, original in mapping.items():
        text = text.replace(placeholder, original)
    return text


RETENTION = {
    "ticket": timedelta(days=365 * 2),
    "llm_trace": timedelta(days=30),
    "audio": timedelta(days=7),
}


def retention_action(
    kind: str, created: datetime, legal_hold: bool = False, now: datetime | None = None
) -> str:
    now = now or datetime.now(UTC)
    if legal_hold:
        return "keep (legal hold)"
    return "delete" if now - created > RETENTION[kind] else "keep"
