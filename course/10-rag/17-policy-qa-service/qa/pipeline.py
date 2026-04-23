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
