"""RAG pipeline: chunk, contextualise, hybrid-retrieve, answer with citations."""

from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np
from numpy.typing import NDArray
from rank_bm25 import BM25Okapi

REFUSAL = "I couldn't find this in the policies."
STOP = {
    "the",
    "a",
    "an",
    "of",
    "to",
    "is",
    "are",
    "for",
    "how",
    "what",
    "do",
    "i",
    "my",
    "in",
    "on",
    "be",
    "many",
}


def tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP]


def embed(texts: list[str], dim: int = 512) -> NDArray[np.float32]:
    out = np.zeros((len(texts), dim), dtype=np.float32)
    for i, t in enumerate(texts):
        for tok in tokens(t):
            out[i, int(hashlib.md5(tok.encode()).hexdigest(), 16) % dim] += 1.0
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


@dataclass
class Chunk:
    doc: str
    section: str
    text: str
    title: str = ""

    @property
    def indexed(self) -> str:
        return f"{self.title} > {self.section}\n{self.text}"


def chunk_markdown(doc: str, md: str) -> list[Chunk]:
    title, section, out = doc, "", []
    for block in (b.strip() for b in md.split("\n\n")):
        if block.startswith("# "):
            title = block[2:]
        elif block.startswith("## "):
            section = block[3:]
        elif block:
            out.append(Chunk(doc, section, block, title))
    return out


class LLM(Protocol):
    def complete(self, prompt: str) -> str: ...


class FakeLLM:
    """Extractive stand-in: returns the source sentence with most question overlap, cited."""

    def complete(self, prompt: str) -> str:
        question = set(tokens(prompt.rsplit("Question:", 1)[1]))
        best, best_score = REFUSAL, 1
        for m in re.finditer(r"\[(\d+)\] (.+)", prompt):
            for sentence in re.split(r"(?<=\.) ", m.group(2)):
                score = len(question & set(tokens(sentence)))
                if score > best_score:
                    best, best_score = f"{sentence} [{m.group(1)}]", score
        return best


@dataclass
class Answer:
    answer: str
    citations: list[Chunk] = field(default_factory=list)
    refused: bool = False
