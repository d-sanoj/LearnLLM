"""Modern Python on a document-metadata example."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class Kind(Enum):
    MARKDOWN = "markdown"
    TEXT = "text"
    PYTHON = "python"
    OTHER = "other"


SUFFIX_KIND = {".md": Kind.MARKDOWN, ".txt": Kind.TEXT, ".py": Kind.PYTHON}


@dataclass(frozen=True, slots=True)
class DocMeta:
    path: Path
    kind: Kind
    size_bytes: int

    @property
    def name(self) -> str:
        return self.path.name


def classify(path: Path) -> Kind:
    return SUFFIX_KIND.get(path.suffix.lower(), Kind.OTHER)


def scan(root: Path) -> list[DocMeta]:
    """Return metadata for every visible file below ``root``, sorted by path."""
    items = []
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if path.is_file() and not any(part.startswith(".") for part in relative.parts):
            items.append(DocMeta(path, classify(path), path.stat().st_size))
    return items


def describe(doc: DocMeta) -> str:
    match doc.kind:
        case Kind.MARKDOWN:
            return f"{doc.name}: markdown, {doc.size_bytes} bytes"
        case Kind.TEXT | Kind.PYTHON:
            return f"{doc.name}: {doc.kind.value} source, {doc.size_bytes} bytes"
        case _:
            return f"{doc.name}: unrecognised file"


def largest(docs: list[DocMeta]) -> DocMeta | None:
    return max(docs, key=lambda d: d.size_bytes, default=None)


if __name__ == "__main__":
    for doc in scan(Path(".")):
        print(describe(doc))
