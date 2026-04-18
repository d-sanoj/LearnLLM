"""Text cleaning and metadata extraction for ingestion."""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from typing import Any

ZERO_WIDTH = dict.fromkeys(map(ord, "\u200b\u200c\u200d\ufeff"))


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).translate(ZERO_WIDTH)
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)  # join hyphenated line breaks
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def strip_repeated_lines(pages: list[str], threshold: float = 0.6) -> list[str]:
    """Remove lines that appear on at least `threshold` of pages (headers, footers)."""
    if len(pages) < 2:
        return pages
    counts = Counter(line.strip() for p in pages for line in set(p.splitlines()) if line.strip())
    limit = threshold * len(pages)
    repeated = {line for line, n in counts.items() if n >= limit}
    return ["\n".join(ln for ln in p.splitlines() if ln.strip() not in repeated) for p in pages]


META_LINE = re.compile(r"^(title|updated|acl|doc_type|lang):\s*(.+)$", re.IGNORECASE)


def extract_metadata(text: str) -> tuple[dict[str, Any], str]:
    """Read leading `key: value` lines; returns (metadata, remaining body)."""
    meta: dict[str, Any] = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines) and (m := META_LINE.match(lines[i].strip())):
        key, value = m.group(1).lower(), m.group(2).strip()
        meta[key] = [v.strip() for v in value.split(",")] if key == "acl" else value
        i += 1
    return meta, "\n".join(lines[i:]).strip()


def allowed(meta: dict[str, Any], user_groups: set[str]) -> bool:
    acl = meta.get("acl")
    return not acl or bool(set(acl) & user_groups)
