# Data validation with Pydantic v2

Module 02 · Python for AI Engineering · lesson 3 of 7

**Goal.** Models, validators, JSON Schema export, the basis for structured LLM output.

## Validate at the boundary

LLM applications receive messy input: user JSON, model output, configuration. **Pydantic** turns type hints into runtime validation. Version 2 (30 June 2023) rewrote the core in Rust for speed and introduced the `model_validate`, `model_dump` and `field_validator` names used here.

Key ideas:

- A `BaseModel` subclass declares fields with types and constraints (`Field(min_length=1)`).
- **Validation** raises `ValidationError` with a list of precise errors, ready to return to a caller.
- **Coercion**: in the default "lax" mode `"5"` becomes `5`; `strict=True` forbids it.
- `field_validator` and `model_validator` add custom rules.
- `model_validate_json` parses and validates in one step, which is what you want for model output.
- `model_json_schema()` produces JSON Schema, which later lessons send to LLMs for structured output and tool calling.

## Code

`chat_models.py` defines `ChatMessage` (role limited to system, user, assistant or tool; non-blank content) and `ChatRequest` (at least one message, last message must come from the user, temperature between 0 and 2). The tests show success cases, error cases and the generated JSON Schema.

## Exercises

1. Add a `max_tokens` field that must be positive and test the error location.
2. Add a validator that rejects a request containing two system messages.

## Run it

```bash
cd course/02-python-for-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-pydantic-validation
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Pydantic v2.0 (Jun 30 2023)
- Care: Pydantic v1 vs v2 APIs differ; pin v2 version released before the day.
