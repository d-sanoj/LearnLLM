# Tool schemas and registry

Module 11 · Agents & Tool Calling · lesson 2 of 12

**Goal.** Define tools with Pydantic and JSON Schema; registry with argument validation.

## Describing tools to a model

A model can only call a tool it understands. Each tool needs:

- a **name** (stable, snake_case),
- a **description** that says *when* to use it, not just what it does,
- a **JSON Schema** for its arguments, with types, required fields, enums and bounds.

Generating the schema from a Pydantic model keeps the schema, validation and type hints in one place. A **registry** maps names to implementations and is the single entry point for execution: it looks up the tool, validates the model's arguments against the schema, calls the function and returns a JSON-serialisable result or a structured error the model can read and recover from.

Never trust the model's arguments: validation errors are expected and should go back to the model as observations, not crash the loop.

## Code

`tools.py` defines a `@registry.tool` decorator that takes a Pydantic argument model, exports OpenAI-style tool specs (`{"type": "function", "function": {name, description, parameters}}`), and `execute(name, json_args)` which returns `ToolResult(ok, content)`. It validates with Pydantic and double-checks with `jsonschema` against the exported schema. Tests cover schema export, valid calls, bad JSON, schema violations and unknown tools.

## Exercises

1. Add a `strict` mode that sets `additionalProperties: false` on every schema.
2. Add per-tool timeouts to the registry (preview of lesson 4).

## Run it

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-tool-schemas-registry
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- JSON Schema 2020-12 (Dec 2020)
