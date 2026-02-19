# Multi-head attention, masks and positions

Module 05 · LLM Fundamentals · lesson 8 of 15

**Goal.** Causal masks, multi-head split/merge, sinusoidal and rotary position encodings.

## Three additions that make attention work for language

### Causal masking

A language model predicts the next token, so position t must not see positions after t during training. A **causal mask** (lower-triangular) blocks attention to the future. This is what makes "decoder-only" models like GPT possible to train on whole sequences in parallel.

### Multi-head attention

Instead of one attention with large vectors, split the model dimension into h smaller **heads**, run attention in each independently, then concatenate and project. Different heads can learn different relations (syntax, coreference, position). Introduced in *Attention Is All You Need* (June 2017).

### Position information

Attention by itself ignores order: shuffling tokens shuffles outputs in the same way. Models add position information:

- **Sinusoidal encodings** (Vaswani et al., 2017): fixed sine and cosine waves of different frequencies added to embeddings.
- **Learned absolute embeddings** (GPT-2, 2019).
- **Rotary Position Embedding (RoPE)** (Su et al., April 2021): rotates query and key vectors by an angle proportional to position, so their dot product depends only on the *relative* distance. Most open models since 2023 (Llama, Mistral, Qwen, SmolLM) use RoPE.

## Code

`multihead.py` has `causal_mask(n)`, a `MultiHeadAttention` module (one fused QKV projection, split into heads, attention, merge), `sinusoidal_positions(n, d)` and `apply_rope(x)`. Tests prove that changing future tokens never changes past outputs, that RoPE preserves vector length, and that RoPE scores depend only on the offset between positions.

## Exercises

1. Count the parameters of `MultiHeadAttention(d_model=512, n_heads=8)` by hand and check.
2. Plot `sinusoidal_positions(64, 32)` as an image.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-multihead-masking-positions
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Sinusoidal positions (2017), RoPE (Apr 2021)
