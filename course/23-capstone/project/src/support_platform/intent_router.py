"""Intent routing: keyword baseline plus an optional LoRA-tuned classifier."""

from __future__ import annotations

import hashlib
import re
from typing import Any

import torch

INTENTS = ["billing", "technical", "shipping", "account", "other"]
KEYWORDS = {
    "billing": [
        "refund",
        "charge",
        "charged",
        "invoice",
        "card",
        "price",
        "plan",
        "billing",
        "payment",
        "money",
    ],
    "technical": ["crash", "error", "bug", "upload", "app", "broken", "fails", "slow"],
    "shipping": ["parcel", "delivery", "shipping", "order", "track", "arrive", "courier"],
    "account": ["password", "login", "account", "email", "two-factor", "sign"],
}
LABELLED: list[tuple[str, str]] = [
    ("I was charged twice for my order", "billing"),
    ("When will my refund arrive?", "billing"),
    ("My card keeps getting declined", "billing"),
    ("How much does the Pro plan cost?", "billing"),
    ("Can I get an invoice for last month?", "billing"),
    ("I want my money back", "billing"),
    ("Why is there an extra payment on my statement?", "billing"),
    ("Cancel my billing please", "billing"),
    ("The app crashes when I open it", "technical"),
    ("Upload fails with error E-2210", "technical"),
    ("The website is really slow today", "technical"),
    ("I found a bug in the editor", "technical"),
    ("Error E-1042 shows up at checkout", "technical"),
    ("Sync is broken on my phone", "technical"),
    ("Nothing loads after the update", "technical"),
    ("The export button does nothing", "technical"),
    ("Where is my parcel?", "shipping"),
    ("My delivery is late", "shipping"),
    ("How do I track my order?", "shipping"),
    ("The courier left my package outside", "shipping"),
    ("Can I change my shipping address?", "shipping"),
    ("When will my order arrive?", "shipping"),
    ("Express shipping options?", "shipping"),
    ("Parcel marked delivered but not here", "shipping"),
    ("I forgot my password", "account"),
    ("How do I change my login email?", "account"),
    ("Enable two-factor authentication", "account"),
    ("I can't sign in to my account", "account"),
    ("Delete my account", "account"),
    ("Reset link expired", "account"),
    ("My account is locked", "account"),
    ("Change the name on my profile", "account"),
    ("Do you have a careers page?", "other"),
    ("What are your opening hours?", "other"),
    ("I love your product!", "other"),
    ("Who is your CEO?", "other"),
    ("Are you hiring?", "other"),
    ("Is there a student discount club?", "other"),
    ("Tell me a joke", "other"),
    ("Do you have an office in Berlin?", "other"),
]


def keyword_route(text: str) -> str:
    words = set(re.findall(r"[a-z0-9-]+", text.lower()))
    scores = {intent: sum(w in words for w in kws) for intent, kws in KEYWORDS.items()}
    best = max(scores, key=lambda k: scores[k])
    return best if scores[best] > 0 else "other"


def hash_tokenize(
    texts: list[str], vocab: int = 1024, max_len: int = 24
) -> dict[str, torch.Tensor]:
    """Offline tokenizer for the dry run: hashed words, id 0 is padding."""
    ids = torch.zeros((len(texts), max_len), dtype=torch.long)
    mask = torch.zeros((len(texts), max_len), dtype=torch.long)
    for i, text in enumerate(texts):
        words = re.findall(r"[a-z0-9-]+", text.lower())[:max_len]
        for j, w in enumerate(words):
            ids[i, j] = 1 + int(hashlib.sha1(w.encode()).hexdigest(), 16) % (vocab - 1)
            mask[i, j] = 1
    return {"input_ids": ids, "attention_mask": mask}


class IntentRouter:
    def __init__(self, model: Any | None = None, min_confidence: float = 0.6) -> None:
        self.model, self.min_confidence = model, min_confidence

    def route(self, text: str) -> tuple[str, str]:
        """Returns (intent, decided_by)."""
        if self.model is not None:
            self.model.eval()
            with torch.no_grad():
                probs = torch.softmax(self.model(**hash_tokenize([text])).logits, dim=-1)[0]
            conf, idx = float(probs.max()), int(probs.argmax())
            if conf >= self.min_confidence:
                return INTENTS[idx], "model"
        return keyword_route(text), "keywords"
