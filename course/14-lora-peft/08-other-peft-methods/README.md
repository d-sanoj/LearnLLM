# Other PEFT methods

Module 14 · LoRA, QLoRA & PEFT · lesson 8 of 9

**Goal.** Prefix tuning, prompt tuning, (IA)3 and DoRA compared by trainable parameters and use cases.

## The PEFT zoo

LoRA is the default, but not the only option:

| Method | What trains | Trainable params | Notes |
|---|---|---|---|
| **Prompt tuning** (2021) | A few "virtual token" embeddings prepended to the input | Tiny | Works well only for large models |
| **Prefix tuning** (2021) | Virtual key/value vectors at every layer | Small | More expressive than prompt tuning |
| **(IA)³** (2022) | Learned vectors that rescale keys, values and FFN activations | Tiniest | Very cheap; mergeable |
| **LoRA** (2021) | Low-rank updates of weight matrices | Small | Strong default, mergeable |
| **DoRA** (February 2024) | LoRA on the *direction* of weights plus a learned per-column *magnitude* | LoRA + a little | Often closer to full fine-tuning at low rank |

Choosing: start with LoRA (or DoRA via `use_dora=True`) on all linear layers; consider (IA)³ when adapters must be extremely small or numerous; prompt and prefix tuning mainly for research or very large frozen models.

## Code

`peft_zoo.py` wraps the tiny Llama-style model with each method through PEFT and reports trainable parameters, checking each count against its formula, and runs one forward pass per method. Tests assert the counts and that each wrapped model produces logits.

## Exercises

1. Train each method for 50 steps on a toy next-token task and compare losses.
2. Find which methods `merge_and_unload` supports.

## Run it

```bash
cd course/14-lora-peft
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-other-peft-methods
python peft_zoo.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Prefix tuning (Jan 2021), prompt tuning (Apr 2021), IA3 (May 2022), DoRA (Feb 2024)
