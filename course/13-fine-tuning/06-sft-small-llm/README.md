# SFT of a small causal LM with TRL

Module 13 · Fine-Tuning · lesson 6 of 10

**Goal.** Short SFT run on SmolLM2-135M with a few dozen examples; loss and sample outputs checked.

## Supervised fine-tuning with TRL

TRL (Transformer Reinforcement Learning, Hugging Face) provides `SFTTrainer`, a `Trainer` subclass that understands chat datasets: it applies the tokenizer's chat template, can compute loss on completions only (lesson 3), packs sequences and integrates with PEFT (module 14).

**Dataset formats** accepted by `SFTTrainer` include conversational `messages` and **prompt–completion** pairs:

```python
{"prompt": [{"role": "user", "content": "..."}], "completion": [{"role": "assistant", "content": "..."}]}
```

With prompt–completion data, loss is computed on the completion only by default.

**The model.** SmolLM2-135M-Instruct (Hugging Face, November 2024) is small enough to fine-tune on a laptop CPU in seconds, which makes it ideal for learning the mechanics. Expect it to learn *style and format* quickly; do not expect new reasoning abilities from 24 examples.

**This run** teaches the model to answer like a pirate ("Ahoy matey! ..."): an easily measurable behaviour. We check that training loss falls and that the model applies the style to a question it never saw.

**Version note.** TRL reached 1.0 in March 2026; configuration names (`SFTConfig` fields such as `max_length`, `completion_only_loss`) are those of the pinned 1.x release. Call `model.eval()` before generating after training.

## Code

`sft_train.py` builds the dataset, runs 24 SFT steps on CPU (about 15 s), returns the loss history and generates for a held-out question. The test runs it when the model is in your local Hugging Face cache.

## Exercises

1. Train on `messages` format instead and compare the loss masking behaviour.
2. Lower the learning rate to 1e-5. How many steps until the style appears?

## Run it

```bash
cd course/13-fine-tuning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-sft-small-llm
python sft_train.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- TRL (2020), SmolLM2 (Nov 2024)
- Care: trl 1.0 released Mar 30 2026: pin by day and verify API.
