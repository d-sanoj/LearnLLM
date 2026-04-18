"""Loaders that turn text, Markdown, HTML and PDF files into Documents."""

from __future__ import annotations

from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from pypdf import PdfReader


@dataclass
class Document:
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


def load_text(path: Path) -> list[Document]:
    fmt = "markdown" if path.suffix == ".md" else "text"
    return [Document(path.read_text(encoding="utf-8"), {"source": path.name, "format": fmt})]


class _TextExtractor(HTMLParser):
    SKIP = {"script", "style", "nav", "head"}
    BLOCK = {"p", "h1", "h2", "h3", "li", "div", "br", "tr"}

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.skip_depth = 0
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "title":
            self._in_title = True
        if tag in self.SKIP:
            self.skip_depth += 1
        if tag in self.BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        if tag in self.SKIP:
            self.skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self.skip_depth == 0:
            self.parts.append(data)


def load_html(path: Path) -> list[Document]:
    parser = _TextExtractor()
    parser.feed(path.read_text(encoding="utf-8"))
    lines = [line.strip() for line in "".join(parser.parts).splitlines()]
    text = "\n".join(line for line in lines if line)
    return [Document(text, {"source": path.name, "format": "html", "title": parser.title.strip()})]


def load_pdf(path: Path) -> list[Document]:
    reader = PdfReader(path)
    return [
        Document(page.extract_text().strip(), {"source": path.name, "format": "pdf", "page": i + 1})
        for i, page in enumerate(reader.pages)
    ]


LOADERS = {
    ".txt": load_text,
    ".md": load_text,
    ".html": load_html,
    ".htm": load_html,
    ".pdf": load_pdf,
}


def load_any(path: Path) -> list[Document]:
    try:
        return LOADERS[path.suffix.lower()](path)
    except KeyError:
        raise ValueError(f"unsupported format: {path.suffix}") from None


if __name__ == "__main__":
    here = Path(__file__).parent
    for name in ("sample.pdf", "sample.html"):
        for doc in load_any(here / name):
            print(doc.metadata, repr(doc.text[:60]))
