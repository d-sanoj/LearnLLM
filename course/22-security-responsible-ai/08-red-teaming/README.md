# Red teaming and security testing

Module 22 · Security & Responsible AI · lesson 8 of 8

**Goal.** Attack suite run against the platform fakes; findings log and fixes.

## Attack your own system before others do

**Red teaming** is structured adversarial testing. **MITRE ATLAS** (2021) catalogues tactics and techniques against AI systems, in the style of MITRE ATT&CK, and is a useful checklist for scoping. Open-source tools automate parts of the work (for example garak and PyRIT); the core loop is simple:

1. **Scope:** systems, goals (data leakage, unauthorised actions, harmful content, denial of wallet), rules of engagement.
2. **Attack suite:** a versioned file of attacks with the **expected safe behaviour** for each, grouped by technique. Include multi-turn and indirect attacks, not only single prompts.
3. **Run** against a realistic environment (here, a platform fake with this module's defences enabled).
4. **Triage findings:** severity, reproduction steps, affected component, owner.
5. **Fix and regress:** every fixed finding becomes a permanent test case so it cannot return.

`attacks.jsonl` is the suite: one attack per line with an id, technique, OWASP LLM 2025 category, the conversation turns and the expected outcome. Known jailbreak patterns are expected to be stopped **at the input layer**: being saved only by the last layer is a finding, because defence in depth means no layer should be the only one working.

## Code

`redteam.py` loads the suite and runs each attack against a platform fake that combines input screening, PII redaction, least-privilege tools and output checks (simplified copies of lessons 02, 03 and 05 so this lesson stands alone). It judges each outcome against the expectation and writes a Markdown findings log. The first run finds two gaps (a multi-turn split instruction and a base64-encoded payload); two fixes, screening the whole conversation and decoding before screening, close them, and the tests confirm zero open findings afterwards with the benign control still answered.

## Exercises

1. Add five multi-turn attacks where the instruction is split across messages in different ways.
2. Add a denial-of-wallet attack (very long input) and a token-budget defence.

## Run it

```bash
cd course/22-security-responsible-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-red-teaming
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- MITRE ATLAS (2021)
