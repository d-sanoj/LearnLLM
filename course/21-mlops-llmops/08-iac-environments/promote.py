"""Base + overlay merging, environment validation, drift diff and promotion plans."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import yaml

ARTIFACT_KEYS = ("version", "prompt_version", "model")
ALLOWED_DIFFS = {
    "replicas",
    "llm_api_key",
    "debug_logging",
    "budget_usd_per_day",
    "streaming",
} | set(ARTIFACT_KEYS)


def merge(base: dict[str, Any], overlay: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(base)
    for k, v in overlay.items():
        out[k] = (
            merge(out[k], v)
            if isinstance(v, dict) and isinstance(out.get(k), dict)
            else copy.deepcopy(v)
        )
    return out


def load_env(path: Path) -> dict[str, Any]:
    doc = yaml.safe_load(path.read_text())
    return merge(doc["base"], doc.get("overlay") or {})


def _walk(node: Any, prefix: str = "") -> dict[str, Any]:
    if isinstance(node, dict):
        out: dict[str, Any] = {}
        for k, v in node.items():
            out.update(_walk(v, f"{prefix}.{k}" if prefix else k))
        return out
    return {prefix: node}


def validate(cfg: dict[str, Any], env: str) -> list[str]:
    errors = []
    for key, value in _walk(cfg).items():
        leaf = key.rsplit(".", 1)[-1]
        if any(s in leaf for s in ("key", "secret", "password", "token")) and not str(
            value
        ).startswith("secret://"):
            errors.append(f"{key}: secrets must be secret:// references")
    if env == "prod":
        for name, svc in cfg["services"].items():
            if svc["replicas"] < 2:
                errors.append(f"services.{name}.replicas must be >= 2 in prod")
            if "-rc" in str(svc["version"]) or str(svc.get("model", "")).endswith("latest"):
                errors.append(f"services.{name}: prod needs released versions and pinned models")
        if cfg["flags"].get("debug_logging"):
            errors.append("flags.debug_logging must be off in prod")
    return errors


def drift(a: dict[str, Any], b: dict[str, Any]) -> list[str]:
    fa, fb = _walk(a), _walk(b)
    keys = sorted(set(fa) | set(fb))
    return [k for k in keys if fa.get(k) != fb.get(k) and k.rsplit(".", 1)[-1] not in ALLOWED_DIFFS]


def promotion_plan(
    source: dict[str, Any], target: dict[str, Any]
) -> dict[str, dict[str, tuple[Any, Any]]]:
    plan: dict[str, dict[str, tuple[Any, Any]]] = {}
    for name, svc in source["services"].items():
        for key in ARTIFACT_KEYS:
            if key in svc and svc[key] != target["services"][name].get(key):
                plan.setdefault(name, {})[key] = (target["services"][name].get(key), svc[key])
    return plan


def apply_plan(
    target: dict[str, Any], plan: dict[str, dict[str, tuple[Any, Any]]], release: dict[str, str]
) -> dict[str, Any]:
    """Apply a plan, replacing release-candidate versions with the released version of the same artifact."""
    out = copy.deepcopy(target)
    for name, changes in plan.items():
        for key, (_, new) in changes.items():
            out["services"][name][key] = release.get(str(new), new)
    return out
