# Dataset design for SFT

Module 13 · Fine-Tuning · lesson 2 of 10

**Goal.** Instruction/chat JSONL, dedupe, splits, quality checks and leakage detection.

## Data quality beats data quantity

Supervised fine-tuning (SFT) learns to imitate examples, including their mistakes. Stanford's Alpaca (March 2023) showed a small model could follow instructions after training on 52k generated examples; later work (LIMA) showed ~1,000 carefully curated examples can rival far larger noisy sets.

**Format.** The de facto standard is JSONL with chat messages:

```json
{"messages": [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]}
```

**Pipeline:**

1. **Validate**: roles in order, non-empty content, ends with an assistant turn.
2. **Normalise and deduplicate**: exact duplicates by hash, near-duplicates by normalised text.
3. **Quality filters**: length bounds, refusals where you do not want them, leftover template artefacts ("As an AI language model").
4. **Split** into train/validation/test **by group** (for example by source document or customer), so near-identical examples do not land on both sides.
5. **Leakage check**: no evaluation prompt appears in training data.

## Code

`dataset.py` implements validation, dedupe, filters, a deterministic grouped split (hash of the group key) and a leakage check over `sft_samples.jsonl`. Tests check each step, including that grouped splitting keeps a group on one side.

## Exercises

1. Add near-duplicate detection with character 5-gram Jaccard similarity.
2. Report the token-length distribution with the SmolLM2 tokenizer.

## Run it

```bash
cd course/13-fine-tuning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-sft-dataset-design
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Self-Instruct (Dec 2022), Alpaca (Mar 2023)
