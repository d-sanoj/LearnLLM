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


def test_register_checksum(tmp_path: Path) -> None:
    v = Registry().register(
        "support", "1.0.0", BASE, "abc123", weights(tmp_path, b"x"), {"target": 0.9}
    )
    assert len(v.sha256) == 64 and v.stage == "candidate"


def test_blocked_promotion(tmp_path: Path) -> None:
    reg = Registry()
    reg.register(
        "support",
        "1.0.0",
        BASE,
        "abc",
        weights(tmp_path, b"x"),
        {"target": 0.7, "probe_safety": -0.05},
    )
    with pytest.raises(PromotionBlocked, match="target 0.70 < 0.8; probe_safety dropped 0.05"):
        reg.promote("support", "1.0.0")
