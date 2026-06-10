# Managed fine-tuning APIs and data formats

Module 13 · Fine-Tuning · lesson 10 of 10

**Goal.** Validate fine-tuning JSONL formats offline and estimate cost; no paid calls.

## Fine-tuning through a provider API

Several model providers offer managed fine-tuning: you upload a JSONL file, start a job, and get a private model ID back. OpenAI opened fine-tuning for GPT-3.5 Turbo in August 2023, using the **chat format**:

```json
{"messages": [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]}
```

Providers differ in details (allowed roles, tool-call examples, per-example weights, preference formats, minimum example counts and token limits), so read the current documentation, but the validation steps are always the same, and catching problems **before** upload saves money and time:

- every line is valid JSON with a `messages` list,
- roles are known; at least one `assistant` message; content is a non-empty string,
- each example fits the token limit,
- enough examples (providers typically require at least 10),
- estimated training tokens × epochs × price = expected cost.

Treat uploaded data as leaving your control: check contracts and remove personal data first (module 22).

## Code

`validate_jsonl.py` validates a JSONL file in the chat format, reports errors with line numbers, estimates tokens (≈ 4 characters per token, or an exact tokenizer if you pass one) and estimates training cost for a given price per million tokens and number of epochs. It makes **no API calls**. Tests cover valid files, each error type and the cost arithmetic.

## Exercises

1. Add validation for tool-call examples (`tool_calls` on assistant messages and matching `tool` messages).
2. Use `tiktoken` for exact counts and compare with the 4-characters heuristic.

## Run it

```bash
cd course/13-fine-tuning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 10-managed-finetuning-formats
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- OpenAI fine-tuning for gpt-3.5-turbo (Aug 2023)
