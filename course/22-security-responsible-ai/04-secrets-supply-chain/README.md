# Secrets and supply chain

Module 22 · Security & Responsible AI · lesson 4 of 8

**Goal.** Secret scanning, pip-audit, bandit, pinned and hashed dependencies, SBOM basics.

## What you ship includes what you import

Two everyday risks:

**Leaked secrets.** API keys committed to git stay in history forever; rewriting history is not a fix, so **rotate** the key. Prevention: keep secrets in a manager or environment, add **secret scanning** to pre-commit and CI (tools such as gitleaks, detect-secrets, GitHub secret scanning), and use short-lived credentials where possible.

**Supply chain.** Your dependencies, their dependencies, model weights and container base images are all code you run. Controls:

- **Pin and lock** versions (this course commits `requirements.txt` per module) and, for strict installs, **hashes** (`uv pip compile --generate-hashes`, `pip install --require-hashes`).
- **Audit** for known vulnerabilities: **pip-audit** (released by Trail of Bits with Google support in 2021) checks packages against the PyPI advisory database and OSV.
- **Static analysis for security:** **bandit** flags risky Python patterns (`eval`, `pickle.loads`, `shell=True`, hard-coded passwords, `yaml.load` without a safe loader).
- **SBOM** (software bill of materials) in CycloneDX (2017) or SPDX format lists exactly what is inside an artifact, so you can answer "are we affected?" in minutes.
- **Model files:** prefer `safetensors` over pickle-based checkpoints, which can execute code when loaded.

## Code

`scan_secrets.py` scans text and files for likely secrets using provider-specific patterns plus high-entropy strings, with an allow-list. `audit_deps.py` checks a requirements file for unpinned or unhashed entries, parses `pip-audit --format json` output into a findings summary, and runs `bandit` on a folder. Tests use sample files with fake keys assembled at runtime; pip-audit itself needs network access, so its JSON output is a fixture.

## Exercises

1. Wire `scan_secrets.py` into `.pre-commit-config.yaml` as a local hook.
2. Generate a CycloneDX SBOM for one module with `cyclonedx-py` and list its licences.

## Run it

```bash
cd course/22-security-responsible-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-secrets-supply-chain
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- pip-audit (Sep 2021), CycloneDX (2017)
