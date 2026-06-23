# Adapter evaluation and deployment checklist

Module 14 · LoRA, QLoRA & PEFT · lesson 9 of 9

**Goal.** Adapter registry with versions and eval gates; deployment checklist.

## Shipping adapters safely

Once teams train adapters routinely, you need the same discipline as for any release:

- **Registry**: every adapter has a name, semantic version, base model *and revision*, training data version, hyperparameters, evaluation results and an owner.
- **Eval gates**: an adapter can be promoted from `candidate` to `staging` to `production` only if its scores pass thresholds and do not regress probe sets (module 13, lesson 8).
- **Compatibility**: refuse to attach an adapter to a different base model or revision.
- **Rollback**: production points to a version, so rolling back is a pointer change.
