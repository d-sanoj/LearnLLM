# Mini project: Policy Q&A service

Module 10 · Retrieval-Augmented Generation · lesson 17 of 17

**Goal.** FastAPI /ingest and /ask with citations; end-to-end tests offline.

## Mini project: a policy Q&A service

Time to assemble the module into a service an HR team could actually use:

- `POST /ingest`: upload Markdown policy documents (name plus text). Ingestion is idempotent: unchanged documents are skipped, changed ones are re-chunked, chunks carry the section heading.
- `POST /ask`: `{"question": ...}` returns `{"answer", "citations": [{"doc", "section", "text"}], "refused"}`.
- Retrieval is **hybrid** (hashing "dense" + BM25, fused with RRF), chunks are **contextualised** with their document title and heading, and the answer comes from an LLM behind a port (a fake extractive LLM in tests).
- Answers whose citations do not validate, or questions without evidence above the threshold, return a refusal.

Everything runs offline, so the end-to-end tests run in CI in seconds.

## Code

- `qa/pipeline.py`: chunking, contextualisation, the hybrid index, prompt rendering, the `FakeLLM` and citation validation.
- `qa/app.py`: the FastAPI app factory with the pipeline as a dependency.
- `test_qa_service.py`: ingests two policies, asks answerable, unanswerable and updated-document questions, and checks citations.

## Exercises

1. Swap in the real sentence-transformers embedder and the cross-encoder reranker; keep the tests on fakes.
2. Add the golden-set evaluation from lesson 14 as a test that fails below a recall threshold.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 17-policy-qa-service
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Combines the lessons above
