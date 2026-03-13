# 06 · Prompt Engineering

Prompting as engineering: templates, structure, testing and safety. All lessons run offline with fake or recorded LLM responses.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-03-04T19:17:38Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/06-prompt-engineering
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Anatomy of a prompt](01-prompt-anatomy/) | Chat Completions API (Mar 1 2023) |
| 02 | [Instructions and few-shot examples](02-few-shot-instructions/) | GPT-3 few-shot learning (May 2020) |
| 03 | [Reasoning prompts](03-reasoning-prompts/) | Chain-of-thought (Jan 2022), self-consistency (Mar 2022) |
| 04 | [Structured output prompts](04-structured-prompting/) | JSON mode (Nov 2023), Structured Outputs (Aug 6 2024) |
| 05 | [Prompt templates and versioning](05-prompt-templates/) | Jinja2 (2008) |
| 06 | [Prompts for enterprise tasks](06-enterprise-task-prompts/) | Instruction-tuned LLM APIs (2022-23) |
| 07 | [Prompt injection and defences](07-prompt-injection/) | Term coined Sep 2022, indirect injection (Feb 2023) |
| 08 | [Prompt testing and regression](08-prompt-regression-tests/) | Evals practice (OpenAI Evals, Mar 2023) |
