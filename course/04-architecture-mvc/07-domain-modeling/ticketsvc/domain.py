from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True)
class Email:
    value: str

    def __post_init__(self) -> None:
        if not EMAIL_RE.match(self.value):
            raise ValueError(f"invalid email: {self.value!r}")


class Priority(Enum):
    LOW = 1
    NORMAL = 2
    HIGH = 3


class Status(Enum):
    OPEN = "open"
    ESCALATED = "escalated"
    CLOSED = "closed"


@dataclass
class Comment:
    author: str
    text: str
