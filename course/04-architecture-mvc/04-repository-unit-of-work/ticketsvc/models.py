from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass
class Ticket:
    id: int
    title: str
    status: str = "open"

    def to_dict(self) -> dict[str, object]:
        return asdict(self)
