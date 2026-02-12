import pytest

from ticketsvc.domain import Comment, Email, Priority, Status, Ticket
from ticketsvc.triage import Classification, TriageService


class FakeClassifier:
    def __init__(self, category: str, confidence: float) -> None:
        self.result = Classification(category, confidence)

    def classify(self, text: str) -> Classification:
        return self.result


class MemoryStore:
    def __init__(self) -> None:
        self.tickets: list[Ticket] = []

    def add(self, ticket: Ticket) -> None:
        self.tickets.append(ticket)


def test_value_object_validates_and_is_immutable():
    assert Email("ada@example.com") == Email("ada@example.com")
    with pytest.raises(ValueError):
        Email("not-an-email")
    with pytest.raises(AttributeError):
        Email("a@b.co").value = "x@y.zz"  # type: ignore[misc]
