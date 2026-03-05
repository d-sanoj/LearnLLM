# Structured output prompts

Module 06 · Prompt Engineering · lesson 4 of 8

**Goal.** Ask for JSON, parse with Pydantic, repair and retry on invalid output.

## Getting machine-readable output

Applications need data, not prose. The progression of techniques:

1. **Ask for JSON** in the prompt and include the schema or an example. Works often, fails sometimes (extra prose, markdown fences, trailing commas, missing fields).
2. **Parse defensively**: strip code fences, find the JSON object, validate with Pydantic.
3. **Repair and retry**: on failure, send the model its output and the validation error and ask for a corrected version, a bounded number of times.
4. **Provider features**: *JSON mode* (OpenAI, November 2023) guarantees syntactically valid JSON; *Structured Outputs* (OpenAI, 6 August 2024) constrains generation to a supplied JSON Schema. Module 07 uses these. Even with them, validate: schemas cannot express every business rule.

## Code

`structured.py` defines a `TicketFields` Pydantic model, generates a prompt that embeds its JSON Schema, extracts JSON from messy model output, and runs `extract_with_retry(llm, text)`, which calls any `llm(messages) -> str` function, validates, and on failure appends a repair message containing the error. Tests use a scripted fake LLM that returns a fenced response, an invalid one, then a valid one, and assert the number of calls and the final result.

## Habits

Log every failed parse with the raw output; bound retries; fail clearly after the last attempt; never `eval()` model output.

## Exercises

1. Add a business rule (priority must be "high" if the text says "outage") as a validator and watch the repair loop fix it.
2. Count how often repairs are needed in a recorded set of outputs.

## Run it

```bash
cd course/06-prompt-engineering
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-structured-prompting
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- JSON mode (Nov 2023), Structured Outputs (Aug 6 2024)
- Care: Structured Outputs announced Aug 6 2024 (verified).
