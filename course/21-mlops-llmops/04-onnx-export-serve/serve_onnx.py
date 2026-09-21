"""Serve the ONNX classifier with ONNX Runtime (no torch import needed)."""

from __future__ import annotations

import zlib
from pathlib import Path

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI
from pydantic import BaseModel

LABELS = ["billing", "bug", "account", "how_to", "other"]
VOCAB, MAX_TOKENS = 1024, 16


def encode(
    texts: list[str],
) -> np.ndarray:  # duplicated on purpose: the server must not import training code
    out = np.zeros((len(texts), MAX_TOKENS), dtype=np.int64)
    for i, t in enumerate(texts):
        ids = [1 + zlib.crc32(w.encode()) % (VOCAB - 1) for w in t.lower().split()][:MAX_TOKENS]
        out[i, : len(ids)] = ids
    return out


class Predictor:
    def __init__(self, path: Path) -> None:
        self.session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])

    def logits(self, texts: list[str]) -> np.ndarray:
        result: np.ndarray = self.session.run(["logits"], {"ids": encode(texts)})[0]
        return result

    def predict(self, texts: list[str]) -> list[str]:
        return [LABELS[i] for i in self.logits(texts).argmax(axis=1)]


class Batch(BaseModel):
    texts: list[str]


def create_app(predictor: Predictor) -> FastAPI:
    app = FastAPI(title="onnx-classifier")

    @app.post("/predict")
    def predict(batch: Batch) -> dict[str, list[str]]:
        return {"labels": predictor.predict(batch.texts)}

    return app
