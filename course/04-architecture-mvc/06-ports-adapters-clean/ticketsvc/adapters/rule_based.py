from __future__ import annotations

import re

from ticketsvc.ports import Classification

RULES = {
    "billing": re.compile(r"\b(invoice|refund|charge)\b", re.IGNORECASE),
    "access": re.compile(r"\b(password|login|2fa)\b", re.IGNORECASE),
}


class RuleBasedClassifier:
    def classify(self, text: str) -> Classification:
        for category, pattern in RULES.items():
            if pattern.search(text):
                return Classification(category, 0.9)
        return Classification("general", 0.3)
