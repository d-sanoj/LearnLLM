# Security hardening

Module 23 · Capstone: AI Support Platform · lesson 14 of 22

**Goal.** PII redaction, injection defences and authorization tests.

## Hardening with module 22's playbook

`security.py` adds the input-side defences and the tests prove the authorisation model end to end:

- **PII redaction (NFR-4):** emails, phone numbers and card numbers (Luhn-checked) are replaced with typed placeholders before a question reaches retrieval, the model or the logs. Redaction is plugged into `QAService` through the `preprocess` hook from lesson 09, so no Q&A code changed.
- **Injection screening:** questions matching known injection patterns (after Unicode normalisation and removal of zero-width characters) are refused via `RejectedInput`. This is one layer of several: retrieved text is already delimited as data in the system prompt (lesson 09), tools are scope-checked and side effects need approval (lesson 10), and outputs are cited and validated.
- **Authorisation tests:** a table of (role, tenant, request, expected status) cases runs against the real app: customers cannot list other customers' tickets, no one can read another tenant's data, tampered tokens get 401, missing scopes get 403.

The OWASP Top 10 for LLM Applications (2025 edition) entries addressed here: LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM06 Excessive Agency (scopes and approvals) and LLM10 Unbounded Consumption (limits and budgets from lessons 08 and 13).

## Exercises

1. Add the lesson 22 red-team suite as a test that runs against `/ask` and `/agent/chat`.
2. Restore redacted values in the answer for the requesting user only, as in module 22 lesson 03.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- OWASP LLM Top 10 (2023-2025)
