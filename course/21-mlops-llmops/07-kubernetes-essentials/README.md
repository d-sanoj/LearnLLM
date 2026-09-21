# Kubernetes essentials

Module 21 · Deployment, MLOps & LLMOps · lesson 7 of 10

**Goal.** Deployments, services, probes and autoscaling; manifests validated offline.

## The objects you will meet first

**Kubernetes** (open-sourced by Google in June 2014) runs containers across a cluster from declarative manifests. The few objects that cover most services:

- **Deployment:** desired replicas of a pod template; handles rolling updates (`maxSurge`, `maxUnavailable`).
- **Pod spec essentials:** pinned image, `resources.requests` (what the scheduler reserves) and `limits` (hard caps), environment from **ConfigMaps** and **Secrets**, a non-root `securityContext`.
- **Probes:** `readinessProbe` (take traffic?) and `livenessProbe` (restart?). Slow-starting model servers also need a `startupProbe` so liveness does not kill them while weights load.
- **Service:** stable virtual IP and DNS name selecting pods by labels.
- **HorizontalPodAutoscaler (HPA):** scales replicas on CPU or custom metrics. For LLM servers, CPU is a poor signal; queue depth, in-flight requests or tokens per second are better (needs a metrics adapter).

`k8s/` holds manifests for the triage service: a Deployment, a Service and an HPA (`autoscaling/v2`).

**This box has no cluster**, so the manifests are **validated statically**. With a local cluster (kind, minikube) you would run `kubectl apply --dry-run=server -f k8s/` and then `kubectl apply -f k8s/`.

## Code

`validate_k8s.py` loads the manifests and checks: required fields per kind, pinned image tags, requests and limits on every container, readiness and liveness probes, non-root security context, no literal secrets in `env`, the Service selector matching the Deployment's pod labels and target port matching a container port, and the HPA targeting an existing Deployment with sane bounds. Tests validate the real manifests and broken copies.

## Exercises

1. Add a PodDisruptionBudget keeping at least one triage pod available during node maintenance.
2. Change the HPA to scale on a custom `inflight_requests` metric.

## Run it

```bash
cd course/21-mlops-llmops
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-kubernetes-essentials
python validate_k8s.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Kubernetes (Jun 2014)
- Care: No cluster is needed: manifests are validated statically.
