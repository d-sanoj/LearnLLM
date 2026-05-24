"""Feedback store with PII redaction, A/B significance and drift checks."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from numpy.typing import NDArray

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\+?\d[\d\s().-]{7,}\d")


def redact(text: str) -> str:
    return PHONE.sub("[phone]", EMAIL.sub("[email]", text))


@dataclass
class FeedbackStore:
    rows: list[dict[str, object]] = field(default_factory=list)

    def add(self, request_id: str, variant: str, thumbs_up: bool, comment: str = "") -> None:
        self.rows.append(
            {
                "request_id": request_id,
                "variant": variant,
                "up": thumbs_up,
                "comment": redact(comment),
            }
        )

    def summary(self) -> pd.DataFrame:
        df = pd.DataFrame(self.rows)
        out = df.groupby("variant")["up"].agg(n="count", ups="sum")
        out["rate"] = out["ups"] / out["n"]
        return out


@dataclass
class ZTest:
    z: float
    p_value: float

    def significant(self, alpha: float = 0.05) -> bool:
        return self.p_value < alpha


def two_proportion_z(success_a: int, n_a: int, success_b: int, n_b: int) -> ZTest:
    pa, pb = success_a / n_a, success_b / n_b
    pooled = (success_a + success_b) / (n_a + n_b)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    z = (pb - pa) / se if se else 0.0
    p = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
    return ZTest(z, p)


def centroid_drift(reference: NDArray[np.float64], recent: NDArray[np.float64]) -> float:
    a, b = reference.mean(axis=0), recent.mean(axis=0)
    return float(1 - a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def psi(reference: list[str], recent: list[str], eps: float = 1e-4) -> float:
    cats = sorted(set(reference) | set(recent))
    ref = pd.Series(reference).value_counts(normalize=True).reindex(cats, fill_value=0) + eps
    cur = pd.Series(recent).value_counts(normalize=True).reindex(cats, fill_value=0) + eps
    return float(((cur - ref) * np.log(cur / ref)).sum())
