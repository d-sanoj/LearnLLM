# Adapter evaluation and deployment checklist

Module 14 · LoRA, QLoRA & PEFT · lesson 9 of 9

**Goal.** Adapter registry with versions and eval gates; deployment checklist.

## Shipping adapters safely

Once teams train adapters routinely, you need the same discipline as for any release:

- **Registry**: every adapter has a name, semantic version, base model *and revision*, training data version, hyperparameters, evaluation results and an owner.
- **Eval gates**: an adapter can be promoted from `candidate` to `staging` to `production` only if its scores pass thresholds and do not regress probe sets (module 13, lesson 8).
- **Compatibility**: refuse to attach an adapter to a different base model or revision.
- **Rollback**: production points to a version, so rolling back is a pointer change.

Deployment checklist:

1. Base model revision pinned and matches the adapter.
2. Target eval ≥ threshold; probe categories within tolerance; safety suite passed.
3. Latency and memory measured with the adapter attached (merged or unmerged).
4. Adapter weights stored as safetensors with a checksum.
5. Canary or A/B rollout with monitoring (module 12), and a rollback plan.
6. Model card: intended use, data, limitations, evaluation.

## Code

`adapter_registry.py` implements an in-memory registry with registration (checksum of the weights file), stage promotion guarded by eval gates, base-compatibility checks, production pointers and rollback. Tests cover registration, a blocked promotion, a successful promotion and rollback, and a compatibility refusal.

## Exercises

1. Persist the registry to SQLite.
2. Generate a Markdown model card from a registry entry.

## Run it

```bash
cd course/14-lora-peft
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 09-adapter-eval-deploy
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Practice
