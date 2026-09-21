import copy
from pathlib import Path

from validate_k8s import load_all, validate

DOCS = load_all(Path(__file__).parent / "k8s")


def by_kind(docs: list[dict], kind: str) -> dict:
    return next(d for d in docs if d["kind"] == kind)


def test_real_manifests_valid() -> None:
    assert {d["kind"] for d in DOCS} == {"Deployment", "Service", "HorizontalPodAutoscaler"}
    assert validate(DOCS) == []


def test_broken_manifests() -> None:
    docs = copy.deepcopy(DOCS)
    dep = by_kind(docs, "Deployment")
    c = dep["spec"]["template"]["spec"]["containers"][0]
    c["image"] = "ghcr.io/example/triage:latest"
    del c["resources"]["limits"]
    del c["readinessProbe"]
    c["env"].append({"name": "API_TOKEN", "value": "hunter2"})
    dep["spec"]["template"]["spec"]["securityContext"] = {}
    by_kind(docs, "Service")["spec"]["ports"][0]["targetPort"] = "grpc"
    by_kind(docs, "HorizontalPodAutoscaler")["spec"]["minReplicas"] = 20
    errors = "\n".join(validate(docs))
    for expected in (
        "pin the image tag",
        "missing limits",
        "missing readinessProbe",
        "API_TOKEN must come from a Secret",
        "runAsNonRoot",
        "targetPort grpc",
        "minReplicas",
    ):
        assert expected in errors


def test_selector_mismatch() -> None:
    docs = copy.deepcopy(DOCS)
    by_kind(docs, "Service")["spec"]["selector"] = {"app": "tickets"}
    assert "selector matches no Deployment" in "\n".join(validate(docs))
