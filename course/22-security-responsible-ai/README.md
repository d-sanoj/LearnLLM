# 22 · Security & Responsible AI

Threat modelling, abuse defences and responsible AI practice.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-10-01T17:31:23Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/22-security-responsible-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Threat modelling AI applications](01-threat-modeling/) | STRIDE (1999), OWASP LLM Top 10 v1.0 (Aug 2023), 2025 edition (Nov 18 2024) |
| 02 | [Prompt injection: defence in depth](02-injection-defence-in-depth/) | Indirect prompt injection (Feb 2023) |
| 03 | [PII, privacy and retention](03-pii-privacy/) | GDPR in force (May 2018), Presidio (2019-20) |
| 04 | [Secrets and supply chain](04-secrets-supply-chain/) | pip-audit (Sep 2021), CycloneDX (2017) |
| 05 | [Output safety and guardrails](05-output-safety-guardrails/) | Moderation APIs (2022-23) |
| 06 | [Bias and hallucination evaluation](06-bias-hallucination/) | Gender Shades (Feb 2018), TruthfulQA (Sep 2021) |
| 07 | [Responsible AI documentation](07-responsible-ai-docs/) | Model Cards (Oct 2018), Datasheets (Mar 2018), NIST AI RMF 1.0 (Jan 2023), EU AI Act in force (Aug 1 2024) |
| 08 | [Red teaming and security testing](08-red-teaming/) | MITRE ATLAS (2021) |
