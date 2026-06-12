# LoRA with Hugging Face PEFT

Module 14 · LoRA, QLoRA & PEFT · lesson 3 of 9

**Goal.** LoraConfig, target modules, trainable-parameter count on a tiny model.

## LoRA with the PEFT library

Hugging Face **PEFT** (first released January 2023) implements LoRA and many other methods behind one API:

```python
config = LoraConfig(r=8, lora_alpha=16, lora_dropout=0.05,
                    target_modules=["q_proj", "v_proj"], task_type="CAUSAL_LM")
model = get_peft_model(base_model, config)
model.print_trainable_parameters()
```

- `target_modules` names the linear layers to adapt. Names depend on the architecture (`q_proj`/`k_proj`/`v_proj`/`o_proj` and `gate_proj`/`up_proj`/`down_proj` in Llama-style models such as SmolLM2). `"all-linear"` adapts every linear layer except the output head.
- The wrapped model trains like any `nn.Module` or with `Trainer`/`SFTTrainer` (which accept a `peft_config` directly).
- `save_pretrained` writes only the adapter (`adapter_config.json` + `adapter_model.safetensors`).

## Code

`peft_lora.py` builds a **tiny randomly initialised Llama-style model** from a config (no download), wraps it with LoRA for different target sets, and reports trainable vs total parameters, checking the count against the formula from lesson 2. Tests verify counts, that base weights are frozen, that outputs are unchanged at initialisation, and that `"all-linear"` adapts more modules than attention-only.

## Exercises

1. Print the module names of SmolLM2-135M and choose target modules for it.
2. Compare trainable parameters for r = 4, 16, 64.

## Run it

```bash
cd course/14-lora-peft
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-lora-with-peft
python peft_lora.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- PEFT library (Jan 2023)
