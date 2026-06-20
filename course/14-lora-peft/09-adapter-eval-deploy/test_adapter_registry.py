from pathlib import Path

import pytest

from adapter_registry import Incompatible, PromotionBlocked, Registry

BASE = "HuggingFaceTB/SmolLM2-135M-Instruct"


def weights(tmp_path: Path, content: bytes) -> Path:
    p = tmp_path / f"w{len(content)}.safetensors"
    p.write_bytes(content)
    return p


def to_production(reg: Registry, version: str) -> None:
    reg.promote("support", version)
    reg.promote("support", version)
