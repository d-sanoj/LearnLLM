"""Static validation of the platform's Compose file."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

PUBLIC = {"gateway"}
SECRET_KEYS = re.compile(r"(TOKEN|KEY|SECRET|PASSWORD)", re.I)


def load(path: str | Path) -> dict[str, Any]:
    doc: dict[str, Any] = yaml.safe_load(
        Path(path).read_text()
    )  # resolves YAML anchors and merge keys
    return doc


def _deps(svc: dict[str, Any]) -> dict[str, Any]:
    d = svc.get("depends_on", {})
    return {k: {} for k in d} if isinstance(d, list) else dict(d)


def validate(doc: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    services: dict[str, dict[str, Any]] = doc.get("services", {})
    volumes = set(doc.get("volumes") or {})
    for name, svc in services.items():
        if "image" not in svc and "build" not in svc:
            errors.append(f"{name}: needs image or build")
        image = svc.get("image", "")
        if image and (":" not in image or image.endswith(":latest")):
            errors.append(f"{name}: pin the image tag")
        if "healthcheck" not in svc:
            errors.append(f"{name}: missing healthcheck")
        if svc.get("ports") and name not in PUBLIC:
            errors.append(f"{name}: only {sorted(PUBLIC)} may publish host ports")
        if "restart" not in svc:
            errors.append(f"{name}: missing restart policy")
        for dep, cond in _deps(svc).items():
            if dep not in services:
                errors.append(f"{name}: depends on unknown service {dep}")
            elif (cond or {}).get("condition") != "service_healthy":
                errors.append(f"{name}: depends_on {dep} should wait for service_healthy")
        env = svc.get("environment", {}) or {}
        for key, value in env.items():
            text = str(value)
            if SECRET_KEYS.search(key) and text and not text.startswith("${"):
                errors.append(f"{name}: {key} must come from a variable, not a literal")
            for host in re.findall(r"://([a-z0-9-]+):", text):
                if host not in services:
                    errors.append(f"{name}: {key} points at unknown service {host}")
        for vol in svc.get("volumes", []) or []:
            source = str(vol).split(":", 1)[0]
            if not source.startswith((".", "/")) and source not in volumes:
                errors.append(f"{name}: undeclared named volume {source}")
    errors += _cycle(services)
    return errors


def _cycle(services: dict[str, dict[str, Any]]) -> list[str]:
    visiting: set[str] = set()
    done: set[str] = set()

    def visit(n: str) -> bool:
        if n in visiting:
            return True
        if n in done or n not in services:
            return False
        visiting.add(n)
        found = any(visit(d) for d in _deps(services[n]))
        visiting.discard(n)
        done.add(n)
        return found

    return ["depends_on cycle detected"] if any(visit(n) for n in services) else []


if __name__ == "__main__":
    print(validate(load(Path(__file__).with_name("compose.yaml"))) or "compose ok")
