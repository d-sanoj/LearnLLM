# Quantization basics

Module 14 · LoRA, QLoRA & PEFT · lesson 6 of 9

**Goal.** Absmax int8 and int4 quantisation in NumPy; error vs size; GPTQ, AWQ and GGUF overview.

## Fewer bits per weight

Quantisation stores weights (and sometimes activations) in fewer bits: int8 halves memory compared with bf16, 4-bit quarters it, and memory bandwidth (often the bottleneck when generating tokens) drops accordingly.

**Absmax (symmetric) quantisation** of a block of weights:

```text
scale = max(|w|) / (2^(bits-1) − 1)
q     = round(w / scale)          # integers in [−127, 127] for int8
ŵ     = q · scale                 # dequantised
```

Quantising in small **blocks** (for example 64 weights, each with its own scale) limits the damage from outliers: one large weight only coarsens its own block.

Methods you will meet:

| Method | Idea |
|---|---|
| LLM.int8() (2022) | 8-bit matmuls with outlier features kept in 16-bit |
| GPTQ (2022) | Post-training 3–4-bit quantisation, correcting errors layer by layer with second-order information |
| AWQ (2023) | Protect the weights that matter most for activations by scaling before quantising |
| **GGUF** (llama.cpp, August 2023) | File format with many block-quantisation types (Q4_K_M, Q8_0, …) for CPU and edge inference |

Quality loss grows as bits drop; 8-bit is usually near lossless, 4-bit costs a little, below that it depends heavily on the method and model size.

## Code

`quantize.py` implements per-tensor and blockwise absmax quantisation to int8 and int4 in NumPy, packs two int4 values per byte, and measures reconstruction error and size. Tests check round trips, that blockwise beats per-tensor when there are outliers, that int4 errs more than int8, and the packing.

## Exercises

1. Implement asymmetric (zero-point) quantisation and compare errors on ReLU outputs (all positive).
2. Quantise the weights of the tiny Llama from lesson 3 and measure the change in logits.

## Run it

```bash
cd course/14-lora-peft
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-quantization-basics
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- LLM.int8 (Aug 2022), GPTQ (Oct 2022), AWQ (Jun 2023), GGUF (Aug 2023)
