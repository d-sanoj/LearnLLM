# PII, privacy and retention

Module 22 · Security & Responsible AI · lesson 3 of 8

**Goal.** Regex and Presidio redaction, retention policies and data minimisation.

## Collect less, keep it shorter, show it to fewer

Support tickets are full of **personal data**: names, emails, phone numbers, addresses, card numbers. The **GDPR** (applicable since 25 May 2018) and similar laws set principles worth following everywhere: **data minimisation** (collect and send only what the purpose needs), **purpose limitation**, **storage limitation** (delete when no longer needed) and rights such as access and erasure. This is engineering guidance, not legal advice.

Where PII leaks in AI systems: prompts sent to third-party model providers, logs and traces (module 12), fine-tuning datasets, vector indexes, and model outputs.

Techniques:

- **Redaction before the model:** replace PII with typed placeholders (`<EMAIL_1>`) and, when the reply needs it, restore values after the call (**pseudonymisation** with a per-request mapping that is never logged).
- **Detection:** regexes with validation (Luhn checksum for cards) catch structured PII. **Microsoft Presidio** (open-sourced 2019-2020) provides recognisers for many entity types, with optional NLP models for names and locations.
- **Retention policies:** per data class, with automated deletion jobs and legal-hold exceptions.

## Code

`redact.py` detects PII with Presidio's pattern recognisers (email, credit card, phone; no language model needed) plus custom recognisers for ticket ids and UK postcodes, resolves overlaps, pseudonymises text reversibly, and applies a retention policy to records. Tests check detection, round-trip restoration, that logs never contain the originals, and retention decisions.

## Exercises

1. Add Presidio's spaCy-based NLP engine (download `en_core_web_lg`) to detect person names and compare with the regex-only set.
2. Implement an erasure request that removes a customer's records from tickets, logs and the vector index.

## Run it

```bash
cd course/22-security-responsible-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-pii-privacy
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- GDPR in force (May 2018), Presidio (2019-20)
