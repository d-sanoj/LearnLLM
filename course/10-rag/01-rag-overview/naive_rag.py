"""Naive RAG end to end: chunk, embed, retrieve, prompt, generate (with a fake LLM)."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

DOCS = Path(__file__).with_name("policy_docs")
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
    "many",
    "do",
    "i",
    "my",
    "in",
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
    source: str
    text: str


def load_chunks(folder: Path = DOCS) -> list[Chunk]:
    chunks = []
    for path in sorted(folder.glob("*.md")):
        for para in path.read_text().split("\n\n"):
            para = para.strip()
            if para and not para.startswith("#"):
                chunks.append(Chunk(path.name, para))
    return chunks


def build_prompt(question: str, context: list[Chunk]) -> str:
    sources = "\n".join(f"[{i + 1}] ({c.source}) {c.text}" for i, c in enumerate(context))
    return (
        "Answer using only the sources. Cite like [1]. If the answer is not there, say "
        f'"I don\'t know".\n\nSources:\n{sources}\n\nQuestion: {question}\nAnswer:'
    )


class FakeLLM:
    """Picks the source sentence sharing most words with the question."""

    def complete(self, prompt: str) -> str:
        question = prompt.rsplit("Question:", 1)[1]
        q = set(tokens(question.replace("Answer:", "")))
        best, best_overlap = "", 0
        for line in prompt.splitlines():
            m = re.match(r"\[(\d+)\] \([^)]+\) (.*)", line)
            if not m:
                continue
            for sentence in re.split(r"(?<=\.) ", m.group(2)):
                overlap = len(q & set(tokens(sentence)))
                if overlap > best_overlap:
                    best, best_overlap = f"{sentence} [{m.group(1)}]", overlap
        return best if best_overlap >= 2 else "I don't know"


class NaiveRAG:
    def __init__(self, chunks: list[Chunk], llm: FakeLLM | None = None, k: int = 2) -> None:
        self.chunks, self.k, self.llm = chunks, k, llm or FakeLLM()
        self.matrix = embed([c.text for c in chunks])

    def retrieve(self, question: str) -> list[Chunk]:
        sims = self.matrix @ embed([question])[0]
        return [self.chunks[i] for i in np.argsort(-sims)[: self.k]]

    def ask(self, question: str) -> tuple[str, list[Chunk]]:
        context = self.retrieve(question)
        return self.llm.complete(build_prompt(question, context)), context


if __name__ == "__main__":
    rag = NaiveRAG(load_chunks())
    for q in [
        "How many days of annual leave do I get?",
        "What is the meal allowance?",
        "Who is the CEO?",
    ]:
        answer, ctx = rag.ask(q)
        print(q, "->", answer, [c.source for c in ctx])
