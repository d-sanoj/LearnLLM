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
