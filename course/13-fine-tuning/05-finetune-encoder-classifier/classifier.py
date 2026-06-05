"""Fine-tune a small encoder for ticket classification with the Trainer API."""

from __future__ import annotations

import tempfile
from typing import Any

import numpy as np
import torch

BASE = "sentence-transformers/all-MiniLM-L6-v2"
LABELS = ["billing", "technical"]

TRAIN = [
    ("I was charged twice this month", 0),
    ("Please refund my last payment", 0),
    ("My invoice shows the wrong amount", 0),
    ("How do I update my credit card", 0),
    ("Cancel my subscription and stop billing", 0),
    ("Why did my price go up", 0),
    ("I need a receipt for my purchase", 0),
    ("The payment failed at checkout", 0),
    ("Can I pay by bank transfer", 0),
    ("You billed me after I cancelled", 0),
    ("Change my billing address please", 0),
    ("Discount code was not applied to my bill", 0),
    ("I want my money back", 0),
    ("Charge on my card I do not recognise", 0),
    ("Send me last year's invoices", 0),
    ("Upgrade my plan and prorate the cost", 0),
    ("The app crashes when I open it", 1),
    ("I cannot log in after the update", 1),
    ("The page shows error 500", 1),
    ("Sync is not working on my phone", 1),
    ("The API returns a timeout", 1),
    ("Password reset email never arrives", 1),
    ("The website is very slow today", 1),
    ("Notifications stopped working", 1),
    ("Export to CSV produces an empty file", 1),
    ("The search button does nothing", 1),
    ("Video calls keep disconnecting", 1),
    ("I get a blank screen on startup", 1),
    ("The integration with Slack broke", 1),
    ("Uploads fail with a network error", 1),
    ("Dark mode makes text unreadable", 1),
    ("Two-factor codes are rejected", 1),
]
HELD_OUT = [
    ("Refund the duplicate charge", 0),
    ("My card was billed the wrong price", 0),
    ("Where can I download my invoice", 0),
    ("The payment did not go through", 0),
    ("The app freezes on the login screen", 1),
    ("I see an error when uploading files", 1),
    ("The mobile app crashes constantly", 1),
    ("Sync fails with a timeout error", 1),
]


def accuracy(model: Any, tok: Any, data: list[tuple[str, int]]) -> float:
    model.eval()
    with torch.no_grad():
        enc = tok([t for t, _ in data], padding=True, truncation=True, return_tensors="pt")
        preds = model(**enc).logits.argmax(-1).tolist()
    return float(np.mean([p == y for p, (_, y) in zip(preds, data, strict=True)]))


class ListDataset(torch.utils.data.Dataset[dict[str, torch.Tensor]]):
    def __init__(self, tok: Any, data: list[tuple[str, int]]) -> None:
        self.enc = tok([t for t, _ in data], padding=True, truncation=True, max_length=32)
        self.labels = [y for _, y in data]

    def __len__(self) -> int:
        return len(self.labels)

    def __getitem__(self, i: int) -> dict[str, torch.Tensor]:
        item = {k: torch.tensor(v[i]) for k, v in self.enc.items()}
        item["labels"] = torch.tensor(self.labels[i])
        return item


def fine_tune(epochs: int = 8, seed: int = 0) -> dict[str, float]:
    from transformers import (
        AutoModelForSequenceClassification,
        AutoTokenizer,
        Trainer,
        TrainingArguments,
        set_seed,
    )

    set_seed(seed)
    tok = AutoTokenizer.from_pretrained(BASE)
    model = AutoModelForSequenceClassification.from_pretrained(BASE, num_labels=len(LABELS))
    before = accuracy(model, tok, HELD_OUT)
    with tempfile.TemporaryDirectory() as out:
        args = TrainingArguments(
            output_dir=out,
            num_train_epochs=epochs,
            per_device_train_batch_size=8,
            learning_rate=1e-4,
            save_strategy="no",
            report_to=[],
            use_cpu=True,
            seed=seed,
            logging_strategy="no",
        )
        Trainer(model=model, args=args, train_dataset=ListDataset(tok, TRAIN)).train()
    return {
        "before": before,
        "after": accuracy(model, tok, HELD_OUT),
        "train": accuracy(model, tok, TRAIN),
    }


if __name__ == "__main__":
    print(fine_tune())
