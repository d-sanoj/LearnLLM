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


@dataclass
class Ticket:
    id: int
    requester: Email
    text: str
    category: str = "unclassified"
    priority: Priority = Priority.NORMAL
    status: Status = Status.OPEN
    comments: list[Comment] = field(default_factory=list)

    def add_comment(self, author: str, text: str) -> None:
        if self.status is Status.CLOSED:
            raise ValueError("cannot comment on a closed ticket")
        self.comments.append(Comment(author, text))

    def escalate(self) -> None:
        if self.status is not Status.OPEN:
            raise ValueError("only open tickets can be escalated")
        self.status = Status.ESCALATED
        self.priority = Priority.HIGH

    def close(self) -> None:
        if self.status is Status.CLOSED:
            raise ValueError("ticket already closed")
        self.status = Status.CLOSED
