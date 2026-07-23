"""A small OpenAPI 3.1 contract linter."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

METHODS = {"get", "put", "post", "delete", "patch", "head", "options"}


def load(path: str | Path) -> dict[str, Any]:
    doc: dict[str, Any] = yaml.safe_load(Path(path).read_text())
    return doc


def _refs(node: Any) -> list[str]:
    if isinstance(node, dict):
        out = [node["$ref"]] if isinstance(node.get("$ref"), str) else []
        for v in node.values():
            out += _refs(v)
        return out
    if isinstance(node, list):
        return [r for v in node for r in _refs(v)]
    return []


def _resolves(doc: dict[str, Any], ref: str) -> bool:
    if not ref.startswith("#/"):
        return False
    node: Any = doc
    for part in ref[2:].split("/"):
        if not isinstance(node, dict) or part not in node:
            return False
        node = node[part]
    return True


def lint(doc: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not str(doc.get("openapi", "")).startswith("3.1"):
        errors.append("openapi version must be 3.1.x")
    if not doc.get("info", {}).get("version"):
        errors.append("info.version is required")
    seen: dict[str, str] = {}
    for path, item in doc.get("paths", {}).items():
        shared = {p["name"] for p in item.get("parameters", []) if p.get("in") == "path"}
        for method, op in item.items():
            if method not in METHODS:
                continue
            where = f"{method.upper()} {path}"
            op_id = op.get("operationId")
            if not op_id:
                errors.append(f"{where}: missing operationId")
            elif op_id in seen:
                errors.append(f"{where}: duplicate operationId {op_id!r} (also {seen[op_id]})")
            else:
                seen[op_id] = where
            codes = set(map(str, op.get("responses", {})))
            if not any(c.startswith("2") for c in codes):
                errors.append(f"{where}: no 2xx response")
            if not any(c[0] in "45" for c in codes):
                errors.append(f"{where}: no documented error response")
            declared = shared | {
                p["name"] for p in op.get("parameters", []) if p.get("in") == "path"
            }
            for name in re.findall(r"{(\w+)}", path):
                if name not in declared:
                    errors.append(f"{where}: path parameter {name!r} not declared")
    for ref in _refs(doc):
        if not _resolves(doc, ref):
            errors.append(f"unresolved $ref {ref}")
    return errors


if __name__ == "__main__":
    here = Path(__file__).parent / "contracts"
    for f in sorted(here.glob("*.yaml")):
        print(f.name, lint(load(f)) or "ok")
