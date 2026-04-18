# Context assembly and citations

Module 10 · Retrieval-Augmented Generation · lesson 12 of 17

**Goal.** Context budgeting, ordering, source citations and refusal when evidence is missing.

## From chunks to a grounded prompt

Retrieval gives you ranked chunks; the prompt decides whether the model uses them well.

- **Budget.** Reserve tokens for instructions, the question and the answer; fill the rest with chunks in rank order and stop before the limit. Never truncate a chunk mid-sentence silently.
- **Ordering.** Models attend best to the start and end of long contexts ("lost in the middle", Liu et al., July 2023), so put the strongest evidence first (or first and last).
- **Citations.** Number each source and require `[n]` markers; then *verify* that every marker in the answer refers to a provided source, and map markers back to document and page for the UI.
- **Refusal.** If the best score is below a threshold, or nothing survives filtering, do not call the model at all: return "I couldn't find this in the documents".
- **Injection hygiene.** Retrieved text is data, not instructions. Delimit it clearly and tell the model to ignore instructions inside sources (module 22 goes deeper).

## Code

`assemble.py` provides `build_context` (token budget with a pluggable counter), `render_prompt`, `extract_citations` and `validate_answer` (unknown citation numbers and uncited answers are errors), plus `answer_or_refuse`. Tests cover budgeting, ordering, refusal and citation validation.

## Exercises

1. Merge adjacent chunks from the same document before rendering.
2. Render citations as Markdown footnotes with page numbers.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 12-prompt-assembly-citations
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Lost in the Middle (Jul 2023)
