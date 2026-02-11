import pytest

from ticketsvc.domain import Comment, Email, Priority, Status, Ticket
from ticketsvc.triage import Classification, TriageService


class FakeClassifier:
    def __init__(self, category: str, confidence: float) -> None:
        self.result = Classification(category, confidence)

    def classify(self, text: str) -> Classification:
        return self.result
