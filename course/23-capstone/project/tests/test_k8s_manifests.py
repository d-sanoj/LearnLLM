import re
from pathlib import Path
from typing import Any

import yaml

from support_platform.app import create_app

PROJECT = Path(__file__).resolve().parents[1]
DOCS = [
    d
    for f in sorted((PROJECT / "k8s").glob("*.yaml"))
    for d in yaml.safe_load_all(f.read_text())
    if d
]


def kind(k: str) -> dict[str, Any]:
    return next(d for d in DOCS if d["kind"] == k)


def test_deployment_contract_matches_code() -> None:
    dep = kind("Deployment")
    pod = dep["spec"]["template"]["spec"]
    container = pod["containers"][0]
    routes = {getattr(r, "path", "") for r in create_app().routes}
    for probe in ("startupProbe", "readinessProbe", "livenessProbe"):
        assert container[probe]["httpGet"]["path"] in routes
    exposed = re.search(
        r"^EXPOSE (\d+)", (PROJECT / "docker" / "Dockerfile").read_text(), flags=re.M
    )
    assert exposed and container["ports"][0]["containerPort"] == int(exposed.group(1))
    assert not container["image"].endswith(":latest") and ":" in container["image"]
    assert pod["securityContext"]["runAsNonRoot"] is True
    assert {"cpu", "memory"} <= set(container["resources"]["limits"])
    assert all("value" not in e for e in container["env"])  # secrets by reference only
    assert dep["spec"]["strategy"]["rollingUpdate"]["maxUnavailable"] == 0


def test_service_and_hpa() -> None:
    dep, svc, hpa = kind("Deployment"), kind("Service"), kind("HorizontalPodAutoscaler")
    labels = dep["spec"]["template"]["metadata"]["labels"]
    assert all(labels.get(k) == v for k, v in svc["spec"]["selector"].items())
    port_names = {p["name"] for p in dep["spec"]["template"]["spec"]["containers"][0]["ports"]}
    assert svc["spec"]["ports"][0]["targetPort"] in port_names
    assert hpa["spec"]["scaleTargetRef"]["name"] == dep["metadata"]["name"]
    assert 2 <= hpa["spec"]["minReplicas"] <= hpa["spec"]["maxReplicas"]


def test_runbook_covers_alerts() -> None:
    text = (PROJECT / "docs" / "runbook.md").read_text()
    for heading in (
        "Error budget",
        "time to first token",
        "Fallback rate",
        "budget exhausted",
        "dead-letter",
    ):
        assert heading.lower() in text.lower()
    assert "postmortem_template.md" in text
