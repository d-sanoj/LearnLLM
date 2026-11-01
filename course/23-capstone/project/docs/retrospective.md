# Retrospective: capstone v1.0.0

Format: blameless; facts first, then interpretation, then actions.

## What went well
- **Seams paid off.** Hooks planned in lesson 09 (`preprocess`, cache) let security and caching land without editing the
  Q&A code. The `LLMProvider` port made every test offline and deterministic.
- **Tests as a safety net.** 70+ tests ran on every change; refactors in later lessons broke tests, not users.
- **Evaluation gate.** The golden-set gate fails as soon as retrieval or refusal behaviour degrades (`tests/test_evals.py` proves it by raising the refusal threshold).

## What did not go well
- **The composition root changed in six lessons.** `app.py` grew a parameter per cross-cutting concern. A settings-driven
  plugin list would have kept it stable.
- **One golden item still fails.** "How long until I get my money back?" retrieves the right article but the offline
  extractive model cites nothing it can match, so citation accuracy is 0.92, not 1.0. The gate threshold (0.85)
  passes, but the failure is real for paraphrased questions.
- **Load testing came late.** The smoke load found the BM25 rebuild-per-upsert issue only in lesson 19.
- **No real deployment.** Manifests, images and the CI image build are validated statically on the course machine.

## What we learned
- Write the refusal path and its test before the happy path; it shapes the prompt and the API.
- Small deterministic fakes (embedder, model, planner) are worth the effort: they make behaviour reviewable.
- Version consistency and changelog discipline are cheap when automated from the start.

## Actions
| Action | Owner | Due |
|---|---|---|
| Replace the six-lesson `create_app` growth with a component registry | Platform team | next minor |
| Add paraphrase golden items and evaluate with the real embedder and model | Platform team | next minor |
| Run the Locust scenario against staging and fill in `perf/report.md` | Platform team | before GA traffic |
| First real deployment to a staging cluster with the runbook | Platform team | next minor |
