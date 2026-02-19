# Attention from scratch

Module 05 · LLM Fundamentals · lesson 7 of 15

**Goal.** Scaled dot-product attention in PyTorch with shape and softmax-row tests.

## The core operation of a transformer

**Attention** lets every position in a sequence look at every other position and decide how much each one matters. Bahdanau, Cho and Bengio introduced attention for translation in September 2014. *Attention Is All You Need* (Vaswani et al., June 2017) built a whole architecture, the **transformer**, from it.

## Scaled dot-product attention

Each token produces three vectors: a **query** (what am I looking for?), a **key** (what do I contain?) and a **value** (what do I pass on?).

```text
Attention(Q, K, V) = softmax(Q Kᵀ / √d_k) V
```

- `Q Kᵀ` scores every query against every key.
- Dividing by √d_k keeps scores from growing with dimension, which would make softmax saturate and gradients vanish.
- Softmax turns each row of scores into weights that sum to one.
- The output for each position is a weighted average of the values.

An optional **mask** sets some scores to −∞ before softmax so those positions get zero weight (used for padding, and for causal masking in the next lesson).

## Code

`attention.py` implements `scaled_dot_product_attention(q, k, v, mask=None)` in about ten lines of PyTorch and returns both the output and the weights. The tests check shapes, that every weight row sums to one, that masked positions receive zero weight, and that results match PyTorch's built-in `torch.nn.functional.scaled_dot_product_attention` (added in PyTorch 2.0, March 2023).

## Exercises

1. Remove the √d_k scaling and look at how peaked the weights become for d_k = 512.
2. Visualise the weight matrix for a short sentence with random vectors.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-attention-from-scratch
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Bahdanau attention (2014), Attention Is All You Need (Jun 2017)
