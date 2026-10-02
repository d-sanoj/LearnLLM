# Threat modelling AI applications

Module 22 · Security & Responsible AI · lesson 1 of 8

**Goal.** STRIDE walkthrough and OWASP Top 10 for LLM Applications mapped to the platform.

## Thinking like an attacker, systematically

**Threat modelling** asks four questions (Adam Shostack's framing): *What are we building? What can go wrong? What are we going to do about it? Did we do a good job?* Start with a **data-flow diagram**: components, data stores, external actors and the **trust boundaries** data crosses.

**STRIDE** (Loren Kohnfelder and Praerit Garg, Microsoft, 1999) names six threat categories, each violating one security property:

| Threat | Property violated | AI platform example |
|---|---|---|
| **S**poofing | Authentication | Forged JWT to call the triage API as another tenant |
| **T**ampering | Integrity | Poisoned document in the RAG index |
| **R**epudiation | Non-repudiation | Agent refunds with no audit log of who approved |
| **I**nformation disclosure | Confidentiality | Model reveals another customer's ticket |
| **D**enial of service | Availability | Huge prompts exhausting token budget |
| **E**levation of privilege | Authorisation | Prompt injection makes the agent call an admin tool |

The **OWASP Top 10 for LLM Applications, 2025 edition** (published 18 November 2024) lists LLM-specific risks: LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM03 Supply Chain, LLM04 Data and Model Poisoning, LLM05 Improper Output Handling, LLM06 Excessive Agency, LLM07 System Prompt Leakage, LLM08 Vector and Embedding Weaknesses, LLM09 Misinformation, LLM10 Unbounded Consumption.

Rate each threat by **likelihood × impact**, assign mitigations and owners, and revisit the model when the architecture changes.

## Code

`threat_model.py` describes the AI Support Platform's data flows with trust boundaries, generates STRIDE candidate threats for every flow that crosses a boundary, maps threats to OWASP LLM 2025 categories, scores risk and reports unmitigated high risks. Tests check generation, mapping, scoring and that every high risk in the platform model has a mitigation.

## Exercises

1. Add the agent's tool calls to the data-flow model and generate their threats.
2. Add a "residual risk" score after mitigation and sort the report by it.

## Run it

```bash
cd course/22-security-responsible-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-threat-modeling
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- STRIDE (1999), OWASP LLM Top 10 v1.0 (Aug 2023), 2025 edition (Nov 18 2024)
- Care: OWASP LLM list has had newer editions: cite only the 2025 edition (Nov 18 2024, verified).
