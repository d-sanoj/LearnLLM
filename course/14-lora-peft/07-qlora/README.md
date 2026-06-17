# QLoRA explained and dry-run

Module 14 · LoRA, QLoRA & PEFT · lesson 7 of 9

**Goal.** NF4 quantisation simulated in NumPy; QLoRA config built but training marked GPU-only.

## QLoRA: fine-tuning on top of a 4-bit base

**QLoRA** (Dettmers et al., May 2023) made fine-tuning a 65B model possible on a single 48 GB GPU by combining:

1. **4-bit NormalFloat (NF4)** base weights: 16 quantisation levels placed at quantiles of a standard normal distribution, which suits normally distributed weights better than evenly spaced int4 levels.
2. **Double quantisation**: the per-block scales are themselves quantised, saving about 0.37 bits per parameter.
3. **Paged optimisers** to survive memory spikes.
4. **LoRA adapters in bf16** trained on top; the frozen base is dequantised block by block on the fly during the forward and backward passes.

In the Hugging Face stack this is `BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16)` when loading the model, then a normal `LoraConfig`.

**Hardware note.** `bitsandbytes` 4-bit kernels need a supported GPU (CUDA). This lesson therefore *simulates* NF4 in NumPy and only *builds* the QLoRA configuration on CPU; the actual training command is documented for a GPU machine and is not run in tests.

## Code

- `nf4_demo.py`: derives the NF4 code book from normal quantiles, quantises blockwise to the nearest level, and compares error with uniform int4 on normal weights.
- `qlora_config.py`: builds the `BitsAndBytesConfig` and `LoraConfig`, and estimates memory for a model under bf16, int8 and NF4 (with and without double quantisation).

Tests check the code book (16 sorted levels in [−1, 1] including 0), that NF4 beats uniform int4 on normal data, config values and the memory estimates.

## Exercises

1. Run the documented GPU command on a free notebook GPU with SmolLM2-360M.
2. Add double quantisation to `nf4_demo.py` (8-bit scales in blocks of 256) and measure the bits per parameter.

## Run it

```bash
cd course/14-lora-peft
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-qlora
python nf4_demo.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- QLoRA (May 23 2023)
- Care: bitsandbytes needs a CUDA GPU for real QLoRA.
