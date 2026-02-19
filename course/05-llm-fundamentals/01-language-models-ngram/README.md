# What is a language model?

Module 05 · LLM Fundamentals · lesson 1 of 15

**Goal.** Count-based n-gram model, probabilities, perplexity and text generation.

## What a language model is

A **language model** assigns probabilities to sequences of words: how likely is "the printer is jammed" compared with "jammed the is printer"? Generating text is just repeatedly asking "what comes next?" and picking from that distribution.

Claude Shannon built the first ones by hand in *A Mathematical Theory of Communication* (1948), sampling letters and words from counts. An **n-gram model** estimates the next word from the previous n-1 words:

P(w_t | w_{t-1}) = count(w_{t-1}, w_t) / count(w_{t-1})

## Smoothing and perplexity

Unseen pairs would get probability zero, which breaks everything. **Add-k (Laplace) smoothing** adds a small count to every pair.

**Perplexity** measures how surprised the model is by held-out text: the exponential of the average negative log-probability per token. Lower is better; a model that guesses uniformly among V words has perplexity V. Perplexity is still how large neural models are compared during pretraining.

## Code

`bigram_lm.py` trains a bigram model on `corpus.txt` (a short invented set of support-desk sentences), with sentence start and end markers, add-k smoothing, `perplexity()` and seeded `generate()`. The tests check probabilities sum to one, that the model prefers real sentences to shuffled ones, and that generation is reproducible.

Neural language models replace counting with learned functions, but the job (predict the next token) and the metric (perplexity) are the same.

## Exercises

1. Extend to trigrams and compare perplexity on held-out sentences.
2. Plot perplexity against k.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-language-models-ngram
python bigram_lm.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Shannon n-gram text models (1948)
