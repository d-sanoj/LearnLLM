"""A tiny ticket classifier exported to ONNX with a dynamic batch axis."""

from __future__ import annotations

import zlib
from pathlib import Path

import numpy as np
import torch
from torch import nn

LABELS = ["billing", "bug", "account", "how_to", "other"]
VOCAB, MAX_TOKENS = 1024, 16


def encode(texts: list[str]) -> np.ndarray:
    """Hash words into ids; pad with 0 to a fixed length."""
    out = np.zeros((len(texts), MAX_TOKENS), dtype=np.int64)
    for i, t in enumerate(texts):
        ids = [1 + zlib.crc32(w.encode()) % (VOCAB - 1) for w in t.lower().split()][:MAX_TOKENS]
        out[i, : len(ids)] = ids
    return out


class TinyClassifier(nn.Module):
    def __init__(self, dim: int = 32) -> None:
        super().__init__()
        self.emb = nn.Embedding(VOCAB, dim, padding_idx=0)
        self.mlp = nn.Sequential(nn.Linear(dim, 64), nn.ReLU(), nn.Linear(64, len(LABELS)))

    def forward(self, ids: torch.Tensor) -> torch.Tensor:
        mask = (ids != 0).unsqueeze(-1).float()
        pooled = (self.emb(ids) * mask).sum(1) / mask.sum(1).clamp(min=1.0)
        return self.mlp(pooled)


def export(model: nn.Module, path: Path) -> Path:
    import onnx

    model.eval()
    example = torch.from_numpy(encode(["refund please"]))
    torch.onnx.export(
        model,
        (example,),
        str(path),
        input_names=["ids"],
        output_names=["logits"],
        dynamic_axes={"ids": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=17,
        dynamo=False,
    )
    onnx.checker.check_model(onnx.load(str(path)))
    return path


if __name__ == "__main__":
    torch.manual_seed(0)
    print(export(TinyClassifier(), Path("tiny_classifier.onnx")))
