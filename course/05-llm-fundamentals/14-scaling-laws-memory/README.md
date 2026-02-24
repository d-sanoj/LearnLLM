# Scaling laws and memory math

Module 05 · LLM Fundamentals · lesson 14 of 15

**Goal.** Parameter, optimizer and KV-cache memory calculator; Kaplan and Chinchilla heuristics.

## How big, how much data, how much memory?

Two questions come up in every AI project: *will this model fit on our hardware?* and *how much would training cost?* Back-of-the-envelope arithmetic answers both before anyone rents a GPU.

## Parameters and memory

- A GPT-style block has about **12d²** parameters (attention 4d², MLP 8d²), plus embeddings V×d.
- **Inference weights**: parameters × bytes per parameter (fp32 4, bf16/fp16 2, int8 1, 4-bit 0.5). A 7B model needs about 14 GB in bf16, 3.5 GB in 4-bit.
- **Training with Adam in mixed precision** needs about **16 bytes per parameter** (fp16 weights and gradients, fp32 master weights and two Adam moments), before activations. That is the accounting in the ZeRO paper (Rajbhandari et al., October 2019) and why fine-tuning full models is expensive; LoRA (module 14) avoids most of it.
- **KV cache**: 2 × layers × KV heads × head dimension × tokens × batch × bytes.

## Scaling laws

- **Kaplan et al.** (OpenAI, January 2020) found that loss falls as a smooth power law in model size, data and compute.
- **Chinchilla** (Hoffmann et al., DeepMind, March 2022) showed that many models were under-trained: compute-optimal training uses roughly **20 tokens per parameter**. Training compute is about **6 × N × D** FLOPs (N parameters, D tokens).
- Since then, small models are often trained far beyond 20 tokens per parameter (SmolLM2-135M saw trillions of tokens), trading training cost for cheaper inference.

## Code

`model_memory.py` implements these formulas. The tests reproduce GPT-2 small's 124,439,808 parameters exactly, the 16-bytes-per-parameter rule, a 7B model's KV cache size, and a Chinchilla-style budget.

## Exercises

1. How many A100-80GB GPUs would full fine-tuning of a 13B model need for the optimiser state alone?
2. Estimate the training FLOPs for a 1B model on 20B tokens.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 14-scaling-laws-memory
python model_memory.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Scaling laws (Jan 2020), Chinchilla (Mar 2022)
