from __future__ import annotations

from .models import Ticket

KEYWORDS = {"access": ("password", "login", "locked"), "hardware": ("printer", "monitor", "laptop")}


class TriageService:
    def __init__(self) -> None:
        self.tickets: dict[int, Ticket] = {}

    @staticmethod
    def categorise(title: str) -> str:
        lowered = title.lower()
        return next(
            (c for c, words in KEYWORDS.items() if any(w in lowered for w in words)), "other"
        )

    def create(self, title: str) -> Ticket:
        ticket = Ticket(max(self.tickets, default=0) + 1, title, self.categorise(title))
        self.tickets[ticket.id] = ticket
        return ticket

    def page(self, after_id: int, limit: int) -> list[Ticket]:
        return [t for _, t in sorted(self.tickets.items()) if t.id > after_id][:limit]
