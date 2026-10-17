# Q&A API with citations and streaming

Module 23 · Capstone: AI Support Platform · lesson 9 of 22

**Goal.** Authenticated /ask with citations, refusal and SSE streaming.

## The endpoint customers actually use

`api/qa.py` brings auth, retrieval and the gateway together (FR-1, FR-2):

- **`POST /ask`** (scope `ask`): retrieves the caller's tenant chunks, builds a prompt with **numbered sources** (`[1] Title > Heading :: text`), asks the model to answer only from them and cite with `[n]`, then **parses and validates citations**: numbers that do not match a source are dropped. The response contains the answer, the cited sources and a `refused` flag.
- **Refusal:** if the best hit's relevance is below the threshold (settings, lesson 03), the model is not called at all; if the model says it does not know or cites nothing valid, the answer is also treated as a refusal. Refusals offer to open a ticket (US-1).
- **`POST /ask/stream`:** the same flow with **Server-Sent Events**: `token` events as text arrives, then a `citations` event and `done`. Citations are sent at the end because they are only known once the answer is complete.
- **Hooks:** `QAService` accepts an optional `preprocess` function (lesson 14 plugs in PII redaction and injection screening; it raises `RejectedInput` to refuse) and an optional answer cache (lesson 13's semantic cache), so later lessons extend it without editing it.

`app.py` is the composition root: `build_container()` wires settings, database, retriever, ingestion of the sample help centre, gateway and the development identity provider; `create_app()` builds the FastAPI app. Tests use real tokens from the mini provider.

## Exercises

1. Store the conversation (`Message` rows) and include the last two turns in the prompt for follow-up questions.
2. Return a `confidence` value derived from relevance and citation coverage.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- SSE (2015)
