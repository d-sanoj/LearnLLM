"""Recursive, Markdown-structure and semantic chunking."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray

SEPARATORS = ["\n\n", "\n", ". ", " ", ""]


def recursive_split(text: str, size: int, separators: list[str] | None = None) -> list[str]:
    seps = SEPARATORS if separators is None else separators
    if len(text) <= size:
        return [text] if text.strip() else []
    sep, rest = seps[0], seps[1:]
    if sep == "":
        return [text[i : i + size] for i in range(0, len(text), size)]
    pieces = [p + sep for p in text.split(sep)]
    pieces[-1] = pieces[-1][: -len(sep)]
    out: list[str] = []
    buf = ""
    for piece in pieces:
        if len(piece) > size:
            if buf:
                out.append(buf)
                buf = ""
            out.extend(recursive_split(piece, size, rest))
        elif len(buf) + len(piece) <= size:
            buf += piece
        else:
            out.append(buf)
            buf = piece
    if buf:
        out.append(buf)
    return [c.strip() for c in out if c.strip()]


@dataclass
class Section:
    path: list[str]
    text: str
    meta: dict[str, str] = field(default_factory=dict)

    def with_header(self) -> str:
        return f"{' > '.join(self.path)}\n{self.text}" if self.path else self.text


def markdown_sections(md: str) -> list[Section]:
    sections: list[Section] = []
    path: list[str] = []
    buf: list[str] = []

    def flush() -> None:
        body = "\n".join(buf).strip()
        if body:
            sections.append(Section(list(path), body, {"heading": " > ".join(path)}))
        buf.clear()

    for line in md.splitlines():
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            flush()
            level = len(m.group(1))
            path[:] = path[: level - 1] + [m.group(2).strip()]
        else:
            buf.append(line)
    flush()
    return sections


def semantic_split(
    sentences: list[str],
    embed: Callable[[list[str]], NDArray[np.float32]],
    threshold: float = 0.5,
) -> list[list[str]]:
    if not sentences:
        return []
    vecs = embed(sentences)
    vecs = vecs / np.maximum(np.linalg.norm(vecs, axis=1, keepdims=True), 1e-12)
    groups = [[sentences[0]]]
    for i in range(1, len(sentences)):
        if float(vecs[i] @ vecs[i - 1]) < threshold:
            groups.append([])
        groups[-1].append(sentences[i])
    return groups
