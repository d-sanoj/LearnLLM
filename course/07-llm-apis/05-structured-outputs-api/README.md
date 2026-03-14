# Structured outputs with Pydantic

Module 07 · Calling LLM APIs · lesson 5 of 9

**Goal.** JSON Schema from Pydantic models, strict parsing, refusal handling.

## Let the API enforce the schema

Prompting for JSON (module 06) works most of the time. **Structured Outputs**, announced by OpenAI on **6 August 2024**, constrains decoding to a supplied JSON Schema when `strict: true`, so the response always parses and matches the schema. Other providers offer similar features (tool-use with schemas, grammar-constrained decoding in local servers).

## How it is used

- Send `response_format={"type": "json_schema", "json_schema": {"name": ..., "schema": ..., "strict": true}}`.
- Strict mode supports a subset of JSON Schema: every property must be listed in `required` (use a nullable type for optional fields) and `additionalProperties` must be `false`.
- The SDK's `client.chat.completions.parse(response_format=MyPydanticModel)` builds the schema from a Pydantic model and returns `message.parsed` as a model instance.
- The model can **refuse** (safety); then `message.refusal` is set and there is no parsed content. Handle it explicitly.

## Still validate

A schema guarantees *shape*, not *truth*. Business rules (the ticket ID must exist, the date must be in the future) still need checks.

## Code

`structured_api.py` defines a `TicketTriage` model, shows `to_strict_schema()` (what strict mode requires, built by hand from the Pydantic schema), and `triage()` which calls `parse()` and returns either the parsed object or raises `Refused`. Tests run against the fake server, which builds a valid JSON object from whatever schema it receives, and refuses when the input contains `REFUSE`.

## Exercises

1. Add an optional `due_date: date | None` field and check the strict schema.
2. Compare the hand-built schema with the one the SDK sends (inspect the request in the fake server).

## Run it

```bash
cd course/07-llm-apis
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-structured-outputs-api
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Structured Outputs (Aug 6 2024)
