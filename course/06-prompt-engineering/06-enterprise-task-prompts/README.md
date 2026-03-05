# Prompts for enterprise tasks

Module 06 · Prompt Engineering · lesson 6 of 8

**Goal.** Extraction, classification, summarisation and rewriting prompts for support tickets with golden checks.

## The four jobs that pay the bills

Most enterprise LLM features are one of four tasks. Each has a different prompt shape and a different way to check the output.

| Task | Example | Check |
| --- | --- | --- |
| **Extraction** | pull order number, product and requested action from an email | JSON validates; values appear in the source text |
| **Classification** | route a ticket to a team | output is one of the allowed labels |
| **Summarisation** | summarise a long ticket thread for the next agent | length limit; mentions the key facts; no invented facts |
| **Rewriting** | turn an agent's notes into a polite customer reply | keeps required placeholders and facts; tone rules |

Instruction-tuned models made these practical with a prompt instead of a trained model (InstructGPT, 2022; ChatGPT and the Chat Completions API, 2023). The engineering work is in the **checks**: a cheap, deterministic validator after every call catches most bad outputs before a user sees them.

## Code

`tasks.py` has one prompt builder and one validator per task. Validators return a list of problems (empty means pass). Tests run each validator on good and bad outputs, and run the full pipeline with a fake LLM that returns canned outputs, the same structure you will use with a real provider in module 07.

Hallucination check for extraction is simple but effective: every extracted value must appear in the source text.

## Exercises

1. Add a "no personal data" check to the summary validator (email addresses must not appear).
2. Add a fifth task, translation, with a length-ratio check.

## Run it

```bash
cd course/06-prompt-engineering
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-enterprise-task-prompts
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Instruction-tuned LLM APIs (2022-23)
