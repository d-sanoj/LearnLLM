# Save, load and merge adapters

Module 14 · LoRA, QLoRA & PEFT · lesson 5 of 9

**Goal.** Save to safetensors, reload, merge and unload, and swap multiple adapters.

## Adapters as deployable artefacts

A trained LoRA adapter is a small directory:

```text
adapter_config.json        # base model name, r, alpha, target modules
adapter_model.safetensors  # only the LoRA tensors (megabytes)
```

**safetensors** (Hugging Face, September 2022) is the standard weight format: a JSON header plus raw tensor bytes. Unlike pickle-based `.bin` files it cannot execute code on load, and it supports fast zero-copy loading.

Serving options:

| Option | How | Trade-off |
|---|---|---|
| **Merge** | `merge_and_unload()` folds `BA` into `W`, giving a plain model | No overhead; one model per adapter |
| **Load per request** | Keep the base in memory, attach adapters by name, `set_adapter(name)` | Many tenants on one base; small switch cost |
| **Multi-adapter servers** | Inference servers that batch requests for different LoRA adapters together | Best throughput for many adapters |

Always record which base model revision an adapter was trained on: an adapter applied to a different base silently produces garbage.

## Code

`adapters_io.py` uses a tiny randomly initialised Llama-style model: it creates two adapters with different (deterministic, non-zero) weights, saves them with `save_pretrained`, inspects the safetensors file with `safetensors.safe_open`, reloads them with `PeftModel.from_pretrained`, switches between them, and merges one. Tests check file contents, that only LoRA tensors are saved, that switching changes outputs, and that merged outputs equal the adapted model's outputs.

## Exercises

1. Add a check that refuses to load an adapter whose `base_model_name_or_path` differs from the loaded base.
2. Measure the size of the merged model directory vs the adapter directory.

## Run it

```bash
cd course/14-lora-peft
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-adapter-merge-serve
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- safetensors (Sep 2022)
