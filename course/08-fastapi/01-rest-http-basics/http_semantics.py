"""HTTP semantics (RFC 9110) as small, testable rules."""

from __future__ import annotations

import hashlib
import re

SAFE = {"GET", "HEAD", "OPTIONS", "TRACE"}
IDEMPOTENT = SAFE | {"PUT", "DELETE"}
VERBS_IN_PATHS = {"get", "create", "update", "delete", "make", "do", "list"}


def is_safe(method: str) -> bool:
    return method.upper() in SAFE


def is_idempotent(method: str) -> bool:
    return method.upper() in IDEMPOTENT


def status_class(code: int) -> str:
    if not 100 <= code <= 599:
        raise ValueError("not an HTTP status code")
    return {
        1: "informational",
        2: "success",
        3: "redirection",
        4: "client error",
        5: "server error",
    }[code // 100]


def check_resource_path(path: str) -> list[str]:
    """Flag common REST naming problems in a path like /v1/tickets/{id}/comments."""
    problems = []
    segments = [s for s in path.strip("/").split("/") if s and not s.startswith("{")]
    for segment in segments:
        if re.fullmatch(r"v\d+", segment):
            continue
        if segment.lower() in VERBS_IN_PATHS or segment.lower().startswith(tuple(VERBS_IN_PATHS)):
            problems.append(f"verb in path: {segment}")
        if segment != segment.lower() or "_" in segment:
            problems.append(f"use lowercase kebab-case: {segment}")
    return problems


def etag_for(body: bytes) -> str:
    return '"' + hashlib.sha256(body).hexdigest()[:16] + '"'


def conditional_get(body: bytes, if_none_match: str | None) -> tuple[int, bytes, dict[str, str]]:
    tag = etag_for(body)
    headers = {"ETag": tag, "Cache-Control": "private, max-age=60"}
    if if_none_match and tag in {t.strip() for t in if_none_match.split(",")}:
        return 304, b"", headers
    return 200, body, headers
