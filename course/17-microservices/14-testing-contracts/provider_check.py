"""Verify a consumer contract and an OpenAPI contract against a provider app."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml
from fastapi import FastAPI
from fastapi.testclient import TestClient

TYPES: dict[str, type | tuple[type, ...]] = {
    "integer": int,
    "string": str,
    "number": (int, float),
    "boolean": bool,
    "object": dict,
    "array": list,
}
METHODS = {"get", "post", "put", "patch", "delete"}


def type_mismatches(expected: dict[str, str], actual: Any, prefix: str = "") -> list[str]:
    if not isinstance(actual, dict):
        return [f"{prefix or 'body'}: expected object"]
    errors = []
    for key, typ in expected.items():
        if key not in actual:
            errors.append(f"{prefix}{key}: missing")
        elif not isinstance(actual[key], TYPES[typ]) or (
            typ == "integer" and isinstance(actual[key], bool)
        ):
            errors.append(f"{prefix}{key}: expected {typ}, got {type(actual[key]).__name__}")
    return errors


def verify_consumer_contract(app_factory: Any, contract: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for inter in contract["interactions"]:
        client = TestClient(app_factory())  # fresh provider per interaction
        for step in inter["state"]:
            client.request(step["method"], step["path"], json=step.get("json"))
        req = inter["request"]
        r = client.request(req["method"], req["path"], json=req.get("json"))
        exp = inter["response"]
        if r.status_code != exp["status"]:
            errors.append(f"{inter['description']}: status {r.status_code} != {exp['status']}")
            continue
        errors += [
            f"{inter['description']}: {e}" for e in type_mismatches(exp.get("json", {}), r.json())
        ]
    return errors


def operations(doc: dict[str, Any]) -> dict[tuple[str, str], set[str]]:
    """(METHOD, path) -> documented status codes."""
    out = {}
    for path, item in doc.get("paths", {}).items():
        for method, op in item.items():
            if method in METHODS:
                out[(method.upper(), path)] = set(map(str, op.get("responses", {})))
    return out


def compare_openapi(app: FastAPI, contract: dict[str, Any]) -> list[str]:
    provided = operations(app.openapi())
    errors = []
    for op, codes in operations(contract).items():
        if op not in provided:
            errors.append(f"{op[0]} {op[1]}: in contract but not implemented")
            continue
        success = {c for c in codes if c.startswith("2")}
        if not success <= provided[op]:
            errors.append(
                f"{op[0]} {op[1]}: success codes {sorted(success)} not all provided {sorted(provided[op])}"
            )
    return errors


def load_contracts(here: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    consumer = json.loads((here / "consumer_contract.json").read_text())
    openapi = yaml.safe_load(
        (here.parent / "04-api-first-openapi" / "contracts" / "tickets.yaml").read_text()
    )
    return consumer, openapi
