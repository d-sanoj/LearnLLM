# Environments, IaC and secrets

Module 21 · Deployment, MLOps & LLMOps · lesson 8 of 10

**Goal.** Config promotion across dev, stage and prod, overlays and secret handling.

## Same system, different environments

**Infrastructure as code** describes environments in versioned files: **Terraform** (2014) for cloud resources, **Kustomize** (2018, built into `kubectl`) for Kubernetes overlays, Helm, Pulumi and others. The principle is the same everywhere: a **base** shared by all environments plus small **overlays** per environment (dev, staging, prod), all reviewed in pull requests.

Promotion rules that prevent incidents:

- **Promote artifacts, not rebuilds:** the exact image digest and prompt version tested in staging are what reach production.
- **Overlays change only what must differ:** replicas, resource sizes, endpoints, feature flags. Anything else that differs is drift.
- **Secrets are references, never values** in the repository (a secret manager path or a sealed secret).
- **Production has stricter invariants:** more than one replica, no debug flags, pinned model ids, budgets set.

`envs/dev.yaml` and `envs/prod.yaml` are overlays on a base configuration for the AI Support Platform.

## Code

`promote.py` deep-merges a base with an environment overlay, validates the result (secrets only as `secret://` references, production invariants), computes a diff between environments that flags unexpected differences outside an allow-list, and builds a promotion plan that copies the tested artifact versions from one environment to the next. Tests cover merging, validation and promotion.

## Exercises

1. Add a staging overlay and require that staging and production differ only in the allow-listed keys.
2. Generate a Kustomize `kustomization.yaml` from the merged config.

## Run it

```bash
cd course/21-mlops-llmops
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-iac-environments
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Terraform (2014), Kustomize (2018)
