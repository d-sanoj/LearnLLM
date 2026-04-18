"""Contextual retrieval: prepend document context to each chunk before indexing."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from rank_bm25 import BM25Okapi

DOCUMENTS = {
    "acme-q2-2023.md": (
        "# ACME Corp quarterly report Q2 2023\n\n## Revenue\n\n"
        "Revenue grew 3% over the previous quarter.\n\n## Headcount\n\nHeadcount was flat."
    ),
    "globex-q2-2023.md": (
        "# Globex Inc quarterly report Q2 2023\n\n## Revenue\n\n"
        "Revenue fell 2% over the previous quarter.\n\n## Headcount\n\nHeadcount grew by 40 people."
    ),
    "initech-outlook-2023.md": (
        "# Initech annual outlook 2023\n\n## Guidance\n\nGuidance is unchanged.\n\n"
        "## Products\n\nTwo product launches are planned."
    ),
}

GOLDEN = [
    ("How did ACME revenue change?", "acme-q2-2023.md#0"),
    ("How did Globex revenue change?", "globex-q2-2023.md#0"),
    ("What happened to Globex headcount?", "globex-q2-2023.md#1"),
    ("What happened to ACME headcount?", "acme-q2-2023.md#1"),
]


@dataclass
class Chunk:
    id: str
    text: str
    context: str = ""

    @property
    def indexed_text(self) -> str:
        return f"{self.context}\n{self.text}" if self.context else self.text


def split(doc_id: str, md: str) -> list[tuple[str, str]]:
    """Return (section heading, paragraph) pairs for body paragraphs."""
    out, heading = [], ""
    for block in md.split("\n\n"):
        if block.startswith("## "):
            heading = block[3:]
        elif not block.startswith("#"):
            out.append((heading, block))
    return out


def fake_context(document: str, heading: str, chunk: str) -> str:
    """Stands in for an LLM call that situates the chunk within the document."""
    title = document.splitlines()[0].lstrip("# ")
    return f"This chunk is from the {title}, section {heading}."


def build_chunks(contextualise: Callable[[str, str, str], str] | None) -> list[Chunk]:
    chunks = []
    for doc_id, md in DOCUMENTS.items():
        for i, (heading, para) in enumerate(split(doc_id, md)):
            ctx = contextualise(md, heading, para) if contextualise else ""
            chunks.append(Chunk(f"{doc_id}#{i}", para, ctx))
    return chunks


def tokenize(t: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", t.lower())


def search(chunks: list[Chunk], query: str) -> Chunk:
    bm = BM25Okapi([tokenize(c.indexed_text) for c in chunks])
    scores = bm.get_scores(tokenize(query))
    return chunks[int(scores.argmax())]


def recall_at_1(contextualise: Callable[[str, str, str], str] | None) -> float:
    chunks = build_chunks(contextualise)
    return sum(search(chunks, q).id == gold for q, gold in GOLDEN) / len(GOLDEN)


if __name__ == "__main__":
    print("plain", recall_at_1(None), "contextual", recall_at_1(fake_context))
