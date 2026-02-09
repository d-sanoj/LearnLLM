from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from .domain import Email, Priority, Ticket

URGENT_WORDS = ("outage", "down", "urgent", "security")


@dataclass(frozen=True)
class Classification:
    category: str
    confidence: float


class Classifier(Protocol):
    def classify(self, text: str) -> Classification: ...


class TicketStore(Protocol):
    def add(self, ticket: Ticket) -> None: ...
