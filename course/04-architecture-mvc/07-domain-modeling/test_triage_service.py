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


def test_aggregate_protects_invariants():
    ticket = Ticket(1, Email("a@b.co"), "help")
    ticket.add_comment("agent", "looking")
    ticket.close()
    assert ticket.comments == [Comment("agent", "looking")]
    with pytest.raises(ValueError, match="closed"):
        ticket.add_comment("agent", "late")
    with pytest.raises(ValueError):
        ticket.escalate()


def test_confident_classification_sets_category():
    store = MemoryStore()
    service = TriageService(FakeClassifier("billing", 0.9), store)
    ticket = service.submit("ada@example.com", "Question about my invoice")
    assert (ticket.category, ticket.status, ticket.priority) == (
        "billing",
        Status.OPEN,
        Priority.NORMAL,
    )
    assert store.tickets == [ticket]


def test_low_confidence_escalates_to_human():
    service = TriageService(FakeClassifier("general", 0.2), MemoryStore())
    ticket = service.submit("ada@example.com", "weird noise")
    assert ticket.status is Status.ESCALATED and ticket.category == "unclassified"
    assert "human" in ticket.comments[0].text


def test_urgent_words_raise_priority_and_ids_increment():
    service = TriageService(FakeClassifier("access", 0.95), MemoryStore())
    a = service.submit("ada@example.com", "Urgent: VPN is down")
    b = service.submit("bob@example.com", "reset my password")
    assert a.priority is Priority.HIGH and b.priority is Priority.NORMAL
    assert (a.id, b.id) == (1, 2)


def test_validation_errors():
    service = TriageService(FakeClassifier("x", 1.0), MemoryStore())
    with pytest.raises(ValueError, match="empty"):
        service.submit("ada@example.com", "   ")
    with pytest.raises(ValueError, match="invalid email"):
        service.submit("nope", "text")
