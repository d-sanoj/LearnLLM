# 12 · Evaluation & Observability

Measure quality offline and watch the system online.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-05-21T13:08:32Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/12-evaluation-observability
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Why LLM evaluation is hard](01-why-eval-hard/) | BLEU (2002), ROUGE (2004), MMLU (Sep 2020), HELM (Nov 2022) |
| 02 | [Golden datasets and an eval harness](02-golden-datasets-harness/) | Evals practice |
| 03 | [Metrics and scorers](03-metrics-scorers/) | F1 and EM (SQuAD, 2016) |
| 04 | [LLM-as-a-judge](04-llm-as-judge/) | MT-Bench and LLM-as-a-judge (Jun 2023) |
| 05 | [Eval gating in CI](05-eval-ci-gating/) | Continuous integration (2000s) |
| 06 | [Tracing with OpenTelemetry](06-tracing-otel/) | OpenTelemetry (May 2019) |
| 07 | [Metrics with Prometheus](07-metrics-prometheus/) | Prometheus (2012, public 2015) |
| 08 | [Feedback loops, A/B tests and drift](08-online-feedback-drift/) | A/B testing practice, PSI drift metric |
