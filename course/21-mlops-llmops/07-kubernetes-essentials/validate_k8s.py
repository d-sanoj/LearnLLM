"""Static validation of the triage service's Kubernetes manifests."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

SECRETISH = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD)", re.I)


def load_all(folder: Path) -> list[dict[str, Any]]:
    docs: list[dict[str, Any]] = []
    for f in sorted(folder.glob("*.yaml")):
        docs += [d for d in yaml.safe_load_all(f.read_text()) if d]
    return docs


def _containers(dep: dict[str, Any]) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = dep["spec"]["template"]["spec"]["containers"]
    return result


def check_deployment(dep: dict[str, Any]) -> list[str]:
    name, errors = dep["metadata"]["name"], []
    spec = dep["spec"]
    pod_labels = spec["template"]["metadata"].get("labels", {})
    if not all(pod_labels.get(k) == v for k, v in spec["selector"]["matchLabels"].items()):
        errors.append(f"{name}: selector does not match pod labels")
    if not spec["template"]["spec"].get("securityContext", {}).get("runAsNonRoot"):
        errors.append(f"{name}: pod must set runAsNonRoot")
    for c in _containers(dep):
        cn = f"{name}/{c['name']}"
        image = c.get("image", "")
        if ":" not in image.split("/")[-1] or image.endswith(":latest"):
            errors.append(f"{cn}: pin the image tag")
        res = c.get("resources", {})
        for part in ("requests", "limits"):
            if not {"cpu", "memory"} <= set(res.get(part, {})):
                errors.append(f"{cn}: missing {part} for cpu/memory")
        for probe in ("readinessProbe", "livenessProbe"):
            if probe not in c:
                errors.append(f"{cn}: missing {probe}")
        for env in c.get("env", []):
            if SECRETISH.search(env["name"]) and "value" in env:
                errors.append(f"{cn}: {env['name']} must come from a Secret, not a literal value")
    return errors


def check_service(svc: dict[str, Any], deployments: list[dict[str, Any]]) -> list[str]:
    name, sel = svc["metadata"]["name"], svc["spec"]["selector"]
    for dep in deployments:
        labels = dep["spec"]["template"]["metadata"]["labels"]
        if all(labels.get(k) == v for k, v in sel.items()):
            ports = {p.get("name") for c in _containers(dep) for p in c.get("ports", [])}
            ports |= {p["containerPort"] for c in _containers(dep) for p in c.get("ports", [])}
            bad = [p["targetPort"] for p in svc["spec"]["ports"] if p["targetPort"] not in ports]
            return [f"{name}: targetPort {b} not exposed by pods" for b in bad]
    return [f"{name}: selector matches no Deployment"]


def check_hpa(hpa: dict[str, Any], deployments: list[dict[str, Any]]) -> list[str]:
    spec, name, errors = hpa["spec"], hpa["metadata"]["name"], []
    target = spec["scaleTargetRef"]["name"]
    if target not in {d["metadata"]["name"] for d in deployments}:
        errors.append(f"{name}: scale target {target} not found")
    if not 1 <= spec.get("minReplicas", 1) <= spec["maxReplicas"]:
        errors.append(f"{name}: need 1 <= minReplicas <= maxReplicas")
    return errors


def validate(docs: list[dict[str, Any]]) -> list[str]:
    deps = [d for d in docs if d["kind"] == "Deployment"]
    errors: list[str] = []
    for d in docs:
        if not {"apiVersion", "kind", "metadata", "spec"} <= set(d):
            errors.append(f"{d.get('kind', '?')}: missing top-level fields")
            continue
        if d["kind"] == "Deployment":
            errors += check_deployment(d)
        elif d["kind"] == "Service":
            errors += check_service(d, deps)
        elif d["kind"] == "HorizontalPodAutoscaler":
            errors += check_hpa(d, deps)
    return errors


if __name__ == "__main__":
    print(validate(load_all(Path(__file__).parent / "k8s")) or "manifests ok")
