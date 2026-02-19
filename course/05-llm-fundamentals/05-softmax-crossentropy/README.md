# Softmax, cross-entropy and perplexity

Module 05 · LLM Fundamentals · lesson 5 of 15

**Goal.** Numerically stable softmax and loss; link loss to perplexity.

## From scores to probabilities to a loss

A language model's last layer outputs one raw score, a **logit**, per vocabulary token. **Softmax** turns logits into probabilities: exponentiate, then divide by the sum. The training loss is **cross-entropy**: the negative log-probability the model gave to the token that actually came next. Both ideas come from information theory (Shannon, 1948).

## Numerical stability

`exp(1000)` overflows. Softmax is unchanged if you subtract any constant from all logits, so subtract the maximum first. For the loss, compute **log-softmax** directly with the log-sum-exp trick instead of `log(softmax(x))`, which loses precision for tiny probabilities.

## Loss and perplexity

The average cross-entropy over tokens (in nats) relates directly to perplexity: **perplexity = exp(loss)**. A model that guesses uniformly over V tokens has loss ln(V) and perplexity V. When a training log says the loss fell from 10.8 to 3.0, perplexity fell from about 49,000 (close to a uniform guess over a 50,000-token vocabulary) to about 20.

**Temperature** divides logits before softmax: below 1 sharpens the distribution, above 1 flattens it (used in sampling, later in this module).

## Code

`softmax_ce.py` implements stable `softmax`, `log_softmax`, `cross_entropy` over a batch of target indices, `perplexity` and `softmax_with_temperature`. Tests cover extreme logits, the uniform-loss identity and agreement with a naive implementation where the naive one is safe.

## Exercises

1. Show numerically that adding a constant to logits does not change softmax.
2. Plot the loss of the correct token as its probability goes from 0.01 to 1.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-softmax-crossentropy
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Information theory (1948)
