from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Ticket:
    id: int
    title: str
    category: str
    status: str = "open"
