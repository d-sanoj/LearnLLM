# 13 · Fine-Tuning

Adapting models to tasks; everything runs on CPU with tiny models and tiny datasets.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-05-28T16:43:02Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/13-fine-tuning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Fine-tune, prompt or RAG?](01-finetune-or-not/) | ULMFiT (Jan 2018), BERT (Oct 2018) |
| 02 | [Dataset design for SFT](02-sft-dataset-design/) | Self-Instruct (Dec 2022), Alpaca (Mar 2023) |
| 03 | [Chat templates and loss masking](03-chat-templates-masking/) | Chat templates in transformers (Oct 2023) |
| 04 | [Training loop mechanics](04-training-loop-mechanics/) | AdamW (Nov 2017), mixed precision (Oct 2017) |
| 05 | [Fine-tune a text classifier](05-finetune-encoder-classifier/) | DistilBERT (Oct 2019) |
| 06 | [SFT of a small causal LM with TRL](06-sft-small-llm/) | TRL (2020), SmolLM2 (Nov 2024) |
| 07 | [Hyperparameters, overfitting and forgetting](07-overfitting-forgetting/) | Elastic Weight Consolidation (Dec 2016) |
| 08 | [Evaluating a fine-tuned model](08-evaluating-finetuned/) | Evaluation practice |
| 09 | [Preference tuning and DPO](09-preference-dpo/) | DPO (May 2023) |
| 10 | [Managed fine-tuning APIs and data formats](10-managed-finetuning-formats/) | OpenAI fine-tuning for gpt-3.5-turbo (Aug 2023) |
