from __future__ import annotations

from ticketsvc.ports import Classification


class FakeLLMClassifier:
    """Deterministic stand-in for a hosted model: confidence grows with keyword hits."""

    def __init__(self, table: dict[str, tuple[str, ...]] | None = None) -> None:
        self.table = table or {"billing": ("invoice", "refund"), "access": ("password", "login")}
        self.calls: list[str] = []

    def classify(self, text: str) -> Classification:
        self.calls.append(text)
        lowered = text.lower()
        best, hits = "general", 0
        for category, words in self.table.items():
            count = sum(w in lowered for w in words)
            if count > hits:
                best, hits = category, count
        confidence = min(0.5 + 0.25 * hits, 0.99) if hits else 0.2
        return Classification(best, confidence)
