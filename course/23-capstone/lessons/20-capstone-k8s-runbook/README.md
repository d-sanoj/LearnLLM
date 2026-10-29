# Kubernetes manifests and runbook

Module 23 · Capstone: AI Support Platform · lesson 20 of 22

**Goal.** Manifests, probes, autoscaling and an on-call runbook.

## Running it, and knowing what to do when it breaks

`k8s/deployment.yaml` and `k8s/service.yaml` apply module 21's Kubernetes lesson to the platform:

- **Deployment** with two replicas, rolling updates with `maxUnavailable: 0`, a pinned image tag, CPU and memory requests and limits, a non-root read-only container, configuration from a ConfigMap and the LLM key from a Secret reference.
- **Probes:** `startupProbe` (the app loads models and indexes at start), `readinessProbe` and `livenessProbe`, all on `/healthz`.
- **HorizontalPodAutoscaler** (in the same file) scaling between 2 and 8 replicas on CPU.
- **Service** exposing port 80 to the pods' named `http` port.

There is no cluster on this box, so `tests/test_k8s_manifests.py` checks the manifests statically *against the code*: the probe path is a real route, the container port matches the Dockerfile's `EXPOSE`, the service selector matches the pod labels, and the HPA targets the Deployment. With a cluster, use `kubectl apply --dry-run=server -f k8s/`.

`docs/runbook.md` is the on-call runbook: for each alert (error budget burn, high time to first token, fallback rate, budget exhaustion, ingestion dead letters) it lists what the alert means, first checks, mitigations and when to escalate, and it links the postmortem template from module 20.

## Exercises

1. Add a PodDisruptionBudget and a NetworkPolicy allowing traffic only from the ingress controller.
2. Run a game day: break one dependency in staging, follow the runbook and improve it.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Kubernetes (2014)
