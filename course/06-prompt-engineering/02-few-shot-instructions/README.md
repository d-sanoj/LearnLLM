# Instructions and few-shot examples

Module 06 · Prompt Engineering · lesson 2 of 8

**Goal.** Clear instructions, example selection and ordering; prompt builder with token budget.

## Show, don't only tell

*Language Models are Few-Shot Learners* (Brown et al., May 2020, the GPT-3 paper) showed that a large model can perform a new task from a handful of examples placed in the prompt, with no training. This is **in-context learning**.

## Writing instructions

- State the task, the allowed outputs and the format first.
- Prefer positive instructions ("answer with one label from the list") to long lists of don'ts.
- Use delimiters (### or XML-style tags) to separate instructions, examples and input.

## Choosing examples

- **Relevance**: examples similar to the input help most. Selecting them per request, by similarity, is called dynamic few-shot.
- **Coverage**: include every label at least once if you can; models copy the label distribution they see.
- **Order**: models are sensitive to order (recency bias); putting the most similar example last is a common choice.
- **Budget**: every example costs tokens on every request. Stop adding examples when the budget is used.

## Code

`fewshot.py` stores labelled `Example`s, scores them against the input by word overlap (Jaccard similarity; embeddings do this better in module 09), selects the top k while ensuring label coverage where possible, orders them so the most similar is last, and builds a prompt that stays under a token budget using a simple `len(text) / 4` estimate. Tests check selection, ordering, coverage and the budget.

## Exercises

1. Replace the token estimate with tiktoken and compare.
2. Add a "diverse" selection mode that avoids near-duplicate examples.

## Run it

```bash
cd course/06-prompt-engineering
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-few-shot-instructions
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- GPT-3 few-shot learning (May 2020)
