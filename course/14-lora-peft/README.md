# 14 · LoRA, QLoRA & PEFT

Parameter-efficient tuning; QLoRA is explained and dry-run because 4-bit training needs a GPU.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-06-09T14:54:01Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/14-lora-peft
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Why parameter-efficient tuning](01-why-peft/) | Adapters (Houlsby et al., Feb 2019) |
| 02 | [LoRA from scratch](02-lora-from-scratch/) | LoRA (Jun 17 2021) |
| 03 | [LoRA with Hugging Face PEFT](03-lora-with-peft/) | PEFT library (Jan 2023) |
| 04 | [Train a LoRA adapter on CPU](04-train-lora-cpu/) | LoRA (2021), SmolLM2 (Nov 2024) |
| 05 | [Save, load and merge adapters](05-adapter-merge-serve/) | safetensors (Sep 2022) |
| 06 | [Quantization basics](06-quantization-basics/) | LLM.int8 (Aug 2022), GPTQ (Oct 2022), AWQ (Jun 2023), GGUF (Aug 2023) |
| 07 | [QLoRA explained and dry-run](07-qlora/) | QLoRA (May 23 2023) |
| 08 | [Other PEFT methods](08-other-peft-methods/) | Prefix tuning (Jan 2021), prompt tuning (Apr 2021), IA3 (May 2022), DoRA (Feb 2024) |
| 09 | [Adapter evaluation and deployment checklist](09-adapter-eval-deploy/) | Practice |
