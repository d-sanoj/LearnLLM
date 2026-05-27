# Feedback loops, A/B tests and drift

Module 12 · Evaluation & Observability · lesson 8 of 8

**Goal.** Thumbs feedback store, A/B significance test and embedding drift check; PII-safe logging.

## Learning from production

Offline evals cover what you anticipated; production shows you the rest.

**Feedback.** Thumbs up/down and optional comments, stored with the request ID, prompt version and model, so you can slice satisfaction by release. Feedback is sparse and biased (unhappy users click more), so treat it as a signal for *where to look*, then review samples.

**A/B tests.** Route a random share of traffic to a variant (new prompt, model or retriever) and compare a success metric. For rates, a **two-proportion z-test** tells you whether the difference is likely real. Decide the metric and sample size *before* starting, and do not stop the test the moment it looks good (peeking inflates false positives).

**Drift.** The world changes: new products, new slang, a marketing campaign. Monitor the input distribution, for example the distance between the **centroid of recent query embeddings** and a reference window, or the **population stability index** (PSI) over topic categories. Alert, then investigate with samples.

**Privacy.** Logs for feedback and drift contain user text. Redact obvious PII (emails, phone numbers) before storage, minimise retention, and restrict access.

## Code

`feedback.py` has a `FeedbackStore` that redacts PII and aggregates with pandas by variant, a `two_proportion_z` test (standard library only), `centroid_drift` and `psi`. Tests check redaction, aggregation, a significant and a non-significant A/B result, and that drift metrics rise for a shifted distribution.

## Exercises

1. Compute the sample size needed to detect a 3-point lift from a 70 % baseline.
2. Add a weekly drift report that prints the five most common new query terms.

## Run it

```bash
cd course/12-evaluation-observability
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-online-feedback-drift
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- A/B testing practice, PSI drift metric
