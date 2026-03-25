# Request and response models

Module 08 · Building APIs with FastAPI · lesson 3 of 12

**Goal.** Pydantic models for input and output, validation errors, response_model filtering.

## Separate what comes in from what goes out

Use different Pydantic models for different directions:

- **Create** model (`TicketCreate`): only the fields a client may send. No `id`, no `created_at`.
- **Update** model (`TicketUpdate`): every field optional, for PATCH.
- **Read** model (`TicketRead`): what the API returns. `response_model` (or the return annotation) **filters** the output, so internal fields such as `internal_notes` never leak, even if the handler returns them by mistake.

This separation is the "View" of MVC in an API: the response schema is the presentation layer.

Pydantic v2 (June 2023) features used: `Field` constraints, `model_config = ConfigDict(extra="forbid")` to reject unknown fields (catching client typos), `model_dump(exclude_unset=True)` for partial updates, and `from_attributes=True` to read from ORM objects later.

## Code

`app/schemas.py` defines the three models. `app/main.py` stores tickets in memory with an internal field and exposes POST (201 plus a `Location` header), GET and PATCH. Tests check validation errors, that unknown fields are rejected, that PATCH only changes sent fields and that `internal_notes` never appears in a response.

## Exercises

1. Add a `tags: list[str]` field limited to five unique tags.
2. Add a computed `age_hours` field to `TicketRead`.

## Run it

```bash
cd course/08-fastapi
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-request-response-models
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Pydantic v2 (Jun 2023)
