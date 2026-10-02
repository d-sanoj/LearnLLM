# Prompt injection: defence in depth

Module 22 · Security & Responsible AI · lesson 2 of 8

**Goal.** Layered controls with a test corpus of attacks and measured block rates.

## No single fix, many layers

**Indirect prompt injection** (Greshake et al., February 2023) showed that instructions hidden in content the model reads (web pages, emails, retrieved documents, tool results) can hijack an LLM application. Because models do not reliably separate instructions from data, **no single filter is sufficient**. Defence in depth combines layers so an attack must beat all of them:

1. **Input screening:** heuristics and classifiers that flag known attack patterns (ignore-previous-instructions, role-play jailbreaks, encoded payloads). Cheap, but easy to evade on its own.
2. **Isolation of untrusted content:** wrap retrieved or user text in clear delimiters, mark it as data, and strip markup that could hide instructions (HTML comments, zero-width characters).
3. **Privilege control:** the model can only call tools the user is allowed to use; high-impact actions need **human approval** (module 11). This limits damage when injection succeeds.
4. **Output checks:** validate the response against a schema, block leaks of the system prompt or secrets, and block unexpected URLs (a common exfiltration channel via rendered images or links).
5. **Monitoring:** log and alert on blocked attempts.

Measure layers with a labelled **attack corpus** plus benign messages: report each layer's block rate and the false-positive rate on benign traffic. Optimise the combination, not one filter.

## Code

`defences.py` implements four layers (input heuristics with Unicode normalisation, untrusted-content isolation, tool permission checks, output leak and exfiltration checks) and a pipeline that runs a scripted "vulnerable model" through them. A built-in corpus of direct and indirect attacks and benign tickets lets tests measure per-layer and combined block rates and false positives.

## Exercises

1. Add 10 new attacks that evade the input heuristics; check that later layers still catch their effects.
2. Replace the heuristics with a small classifier and compare false positives.

## Run it

```bash
cd course/22-security-responsible-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-injection-defence-in-depth
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Indirect prompt injection (Feb 2023)
