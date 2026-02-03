from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Protocol


class Clock(Protocol):
    def now(self) -> dt.datetime: ...


class IdGenerator(Protocol):
    def new_id(self) -> str: ...


@dataclass
class Ticket:
    id: str
    title: str
    created_at: dt.datetime


class TicketService:
    def __init__(self, clock: Clock, ids: IdGenerator) -> None:
        self._clock = clock
        self._ids = ids
        self.tickets: list[Ticket] = []

    def open_ticket(self, title: str) -> Ticket:
        ticket = Ticket(self._ids.new_id(), title, self._clock.now())
        self.tickets.append(ticket)
        return ticket
