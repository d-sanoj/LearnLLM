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
