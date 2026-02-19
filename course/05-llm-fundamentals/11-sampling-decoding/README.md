# Sampling and decoding

Module 05 · LLM Fundamentals · lesson 11 of 15

**Goal.** Greedy, temperature, top-k and top-p implemented and tested on fixed logits.

## Turning probabilities into text

A model outputs a probability for every next token. **Decoding** is the rule for picking one. The rule changes the output as much as the model does.

- **Greedy**: always take the most likely token. Deterministic, but prone to dull, repetitive text.
- **Temperature**: divide logits by T before softmax. T < 1 sharpens (more predictable), T > 1 flattens (more varied); T → 0 approaches greedy.
- **Top-k** (Fan, Lewis and Dauphin, May 2018): keep only the k most likely tokens, renormalise, sample.
- **Top-p / nucleus sampling** (Holtzman et al., April 2019, "The Curious Case of Neural Text Degeneration"): keep the smallest set of tokens whose probabilities sum to at least p. The candidate set adapts: small when the model is confident, large when it is not.
- **Beam search** keeps several candidate sequences; common in translation, rarely used for chat.

APIs expose these as `temperature` and `top_p`. For extraction and classification use low temperature; for brainstorming, higher. Change one knob at a time.

## Code

`sampling.py` implements `greedy`, `apply_temperature`, `top_k_filter`, `top_p_filter` and a combined `sample()` that takes a `torch.Generator` for reproducibility. Tests use fixed logits, so they can assert exactly which tokens survive each filter, and check sampling frequencies over many draws.

## Exercises

1. Sample 1,000 times at T = 0.5, 1 and 2 and plot the histograms.
2. Add a repetition penalty that lowers logits of tokens already generated.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 11-sampling-decoding
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Top-k (Fan et al., 2018), nucleus sampling (Apr 2019)
