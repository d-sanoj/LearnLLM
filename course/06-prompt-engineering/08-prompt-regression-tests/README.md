# Prompt testing and regression

Module 06 · Prompt Engineering · lesson 8 of 8

**Goal.** Golden sets and recorded responses make prompt changes testable offline.

## Making prompt changes safe

A prompt edit that fixes one case often breaks three others. Without measurement, nobody notices until users complain. The fix is the same as for code: **regression tests**.

## Golden sets and recordings

- A **golden set** is a list of inputs with expected outputs (or checks), kept in version control. Start with 20 to 50 real, anonymised cases, including the tricky ones that caused bugs.
- **Recorded responses** store what the model returned for each input and prompt version. Tests replay recordings, so they are fast, free and deterministic; a separate, scheduled job refreshes recordings against the live model.
- **Scorers** turn outputs into numbers: exact match for labels, field-level checks for extraction, rubric or LLM-as-judge for free text (module 12).
- A **gate** fails the build if the new prompt scores worse than the current one by more than a tolerance, or if any "must pass" case fails.

OpenAI open-sourced its **Evals** framework in March 2023, with GPT-4, and made this practice mainstream; the idea is ordinary software testing applied to prompts.

## Code

`golden.jsonl` holds ten labelled tickets, two marked `must_pass`. `recordings/triage_1.0.0.jsonl` and `recordings/triage_1.1.0.jsonl` hold recorded outputs for two prompt versions (the versions from the prompt-templates lesson). `prompt_eval.py` loads them, normalises outputs, scores accuracy per version, lists failures and applies a regression gate. The tests confirm that version 1.1.0 improves accuracy and passes the gate, and that a version that breaks a must-pass case is rejected even if its accuracy is higher.

## Exercises

1. Add a per-label accuracy breakdown to the report.
2. Record a hypothetical 1.2.0 that improves overall accuracy but breaks one must-pass case, and check the gate rejects it.

## Run it

```bash
cd course/06-prompt-engineering
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-prompt-regression-tests
python prompt_eval.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Evals practice (OpenAI Evals, Mar 2023)
