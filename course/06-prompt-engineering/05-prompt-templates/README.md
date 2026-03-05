# Prompt templates and versioning

Module 06 · Prompt Engineering · lesson 5 of 8

**Goal.** Jinja2 templates, prompt registry, semantic versions and a diff report.

## Prompts are code: version them

Hard-coded f-strings scattered across a codebase make prompts impossible to review, test or roll back. Treat prompts as **artifacts**:

- Store them as files under version control, separate from code.
- Render them with a real template engine. **Jinja2** (Armin Ronacher, 2008) gives variables, loops and conditionals, and `StrictUndefined` makes a missing variable an error instead of silently rendering nothing.
- Give each prompt a **name and version**. Bump the version on every behavioural change (semantic versioning: major for incompatible output changes, minor for improvements, patch for typos).
- Keep a **registry** that loads a prompt by name and version, so a deployment pins exactly which prompt it uses and a rollback is a config change.
- Review prompt changes like code, with a **diff** and evaluation results (lesson 8 of this module).

## Code

`prompts/triage_v1.j2` and `prompts/triage_v2.j2` are two versions of a ticket triage prompt; each declares its version in a Jinja comment header. `render.py` implements `PromptRegistry`: it discovers templates, parses the version header, renders with `StrictUndefined`, lists versions, returns the latest, and produces a unified diff between two versions. Tests check rendering, strictness, version parsing and the diff.

## Exercises

1. Add a `triage_v3.j2` that asks for a confidence score and update the tests.
2. Add a check that every template declares a version header.

## Run it

```bash
cd course/06-prompt-engineering
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-prompt-templates
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Jinja2 (2008)
