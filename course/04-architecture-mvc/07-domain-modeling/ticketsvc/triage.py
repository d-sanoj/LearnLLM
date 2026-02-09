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


class TriageService:
    def __init__(self, classifier: Classifier, store: TicketStore, floor: float = 0.6) -> None:
        self.classifier = classifier
        self.store = store
        self.floor = floor
        self._next_id = 1

    def submit(self, requester: str, text: str) -> Ticket:
        if not text.strip():
            raise ValueError("ticket text is empty")
        ticket = Ticket(self._next_id, Email(requester), text.strip())
        self._next_id += 1
        result = self.classifier.classify(ticket.text)
        if result.confidence >= self.floor:
            ticket.category = result.category
        else:
            ticket.escalate()
            ticket.add_comment("system", "low classifier confidence; routed to a human")
        if any(w in ticket.text.lower() for w in URGENT_WORDS):
            ticket.priority = Priority.HIGH
        self.store.add(ticket)
        return ticket
